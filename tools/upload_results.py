#!/usr/bin/env python3
"""Выкладывает на сайт изменившиеся JSON протоколов (data/results/<год>/<id>.json).

JSON хранятся только на компьютере и на сайте: в репозитории их нет (.gitignore), деплой
GitHub Actions эту папку не трогает (exclude в .github/workflows/deploy.yml). Скрипт
сравнивает локальную папку со списком выложенного и по FTP:
  загружает новые и изменившиеся файлы;
  удаляет с сайта файлы, которых больше нет на компьютере.
Остальное в папке (отчёт convert-results-report.html, .part) не выкладывается.

Список выложенного (размер и sha256 каждого файла) лежит на сервере:
data/results/.upload-results.json. При первом запуске его нет, и он берётся из списка
деплоя GitHub Actions (.ftp-deploy-sync-state.json в корне сайта), который раньше
выкладывал эти файлы. Поэтому первый раз запускать надо ДО push, убирающего data/results
из репозитория: после него деплой забудет эти файлы, и скрипт загрузит всё заново.

Перед изменениями скрипт показывает, что сделает, и спрашивает подтверждение. Если
удаляется больше 50 файлов, вопрос задаётся и с ключом -y: так бывает, когда локальная
папка неполная. Файл загружается под именем …part и переименовывается, когда размер
совпал. Прерванную выкладку можно просто запустить ещё раз.

Порядок работы: convert_results.py, потом этот скрипт, потом push календаря.
Иначе ссылка в календаре какое-то время ведёт на «протоколов пока нет».

Запуск из любой папки:
  python tools/upload_results.py [-n] [-y] [--timeout S] [--retries N]

  -n, --dry-run       только показать, что изменится, ничего не менять
  -y, --yes           не спрашивать подтверждение
  --timeout S         тайм-аут FTP в секундах (по умолчанию 60)
  --retries N         повторов при обрыве связи (по умолчанию 3; паузы 1, 2, 4… с)

Настройки FTP — те же, что у check_upload.py --upload: файл tools/check_upload.ini
(формат — в справке check_upload.py).

Код завершения: 0 — всё выложено (или выкладывать нечего); 1 — часть файлов выложить
не удалось, нет связи или выкладка отменена.
"""
import argparse
import ftplib
import hashlib
import io
import json
import os
import posixpath
import re
import sys
import time

import check_upload as cu                               # настройки и помощники FTP, прогресс-бар

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FOLDER = 'data/results'
LOCAL = os.path.join(ROOT, *FOLDER.split('/'))
STATE = '.upload-results.json'                          # список выложенного, в FOLDER на сервере
DEPLOY_STATE = '.ftp-deploy-sync-state.json'            # список деплоя, в корне сайта
FILE_RE = re.compile(r'\d{4}/[^/]+\.json')
MANY_DELETED = 50                                       # больше — спрашивать и с -y
SAVE_EVERY = 100                                        # сохранять список после стольких файлов
SHOW = 15                                               # сколько имён показывать в каждом списке


def read_local(rel):
    """Содержимое файла. Перевод строк — всегда LF: git на Windows мог сделать CRLF,
    а на сайте выложен LF."""
    with open(os.path.join(LOCAL, *rel.split('/')), 'rb') as f:
        return f.read().replace(b'\r\n', b'\n')


def fingerprint(data):
    return {'size': len(data), 'sha256': hashlib.sha256(data).hexdigest()}


def local_state():
    """{путь: {size, sha256}} по локальным файлам <год>/<id>.json."""
    if not os.path.isdir(LOCAL):
        sys.exit(f'нет папки {LOCAL}')
    files = {}
    for year in sorted(os.listdir(LOCAL)):
        folder = os.path.join(LOCAL, year)
        if not os.path.isdir(folder):
            continue
        for name in sorted(os.listdir(folder)):
            rel = f'{year}/{name}'
            if FILE_RE.fullmatch(rel):
                files[rel] = fingerprint(read_local(rel))
    if not files:
        sys.exit(f'в папке {LOCAL} нет ни одного JSON — ничего не делаю')
    return files


def ftp_read(ftp, path):
    """Содержимое файла на FTP или None, если его нет."""
    buf = io.BytesIO()
    try:
        ftp.retrbinary('RETR ' + path, buf.write)
    except ftplib.error_perm as e:
        if str(e).startswith('550'):
            return None
        raise
    return buf.getvalue()


def server_state(ftp, cfg):
    """({путь: {size, sha256}}, пояснение откуда список)."""
    raw = ftp_read(ftp, posixpath.join(cfg['root'], FOLDER, STATE))
    if raw is not None:
        return json.loads(raw)['files'], ''
    raw = ftp_read(ftp, posixpath.join(cfg['root'], DEPLOY_STATE))
    prefix = FOLDER + '/'
    files = {}
    for item in (json.loads(raw)['data'] if raw is not None else []):
        rel = item['name'][len(prefix):] if item['name'].startswith(prefix) else ''
        if item['type'] == 'file' and FILE_RE.fullmatch(rel):
            files[rel] = {'size': item['size'], 'sha256': item['hash']}
    if files:
        return files, f'Первый запуск: список выложенного взят из деплоя GitHub Actions ({len(files)} файлов).'
    return {}, ('Списка выложенного на сервере нет ни у скрипта, ни у деплоя: будут загружены все файлы, '
                'а лишние на сайте останутся.')


class Uploader:
    """Соединение FTP с повторами и список выложенного."""

    def __init__(self, ftp, cfg, state, args):
        self.ftp, self.cfg, self.state, self.args = ftp, cfg, state, args
        self.known = {cfg['root'], posixpath.join(cfg['root'], FOLDER)}

    def path(self, rel):
        return posixpath.join(self.cfg['root'], FOLDER, rel)

    def retry(self, action):
        """Выполняет action(); возвращает '' или текст ошибки. Обрыв связи — переподключение."""
        error = ''
        for attempt in range(self.args.retries + 1):
            try:
                if self.ftp is None:
                    self.ftp = cu.ftp_connect(self.cfg, self.args.timeout)
                action()
                return ''
            except ftplib.error_perm as e:              # отказ сервера — повтор не поможет
                return f'FTP: {e}'
            except ftplib.all_errors as e:
                error = f'FTP: {e or type(e).__name__}'
                if self.ftp is not None:
                    self.ftp.close()
                self.ftp = None
            if attempt < self.args.retries:
                time.sleep(2 ** attempt)
        return error

    def put(self, path, data, on_block=None):
        """Кладёт файл через …part; прежний файл заменяется готовым."""
        part = path + '.part'
        self.ftp.storbinary('STOR ' + part, io.BytesIO(data), 65536, on_block)
        got = cu.ftp_size(self.ftp, part)
        if got != len(data):
            raise ftplib.error_temp(f'загружено {got} байт вместо {len(data)}')
        try:
            self.ftp.rename(part, path)
        except ftplib.error_perm:                       # сервер не даёт переименовать поверх старого файла
            self.ftp.delete(path)
            self.ftp.rename(part, path)

    def upload(self, rel, on_block):
        data = read_local(rel)

        def action():
            cu.ftp_makedirs(self.ftp, posixpath.dirname(self.path(rel)), self.known)
            self.put(self.path(rel), data, on_block)
        error = self.retry(action)
        if not error:
            self.state[rel] = fingerprint(data)
        return error

    def delete(self, rel):
        def action():
            try:
                self.ftp.delete(self.path(rel))
            except ftplib.error_perm as e:              # файла уже нет — это и нужно
                if not str(e).startswith('550') or cu.ftp_size(self.ftp, self.path(rel)) is not None:
                    raise
        error = self.retry(action)
        if not error:
            self.state.pop(rel, None)
        return error

    def save(self):
        data = json.dumps({'version': 1, 'files': dict(sorted(self.state.items()))},
                          separators=(',', ':')).encode()
        return self.retry(lambda: self.put(self.path(STATE), data))


def show(title, names):
    if names:
        print(f'{title}: {len(names)}')
        for rel in names[:SHOW]:
            print('  ' + rel)
        if len(names) > SHOW:
            print(f'  … и ещё {len(names) - SHOW}')


def confirmed(args, deleted):
    many = len(deleted) > MANY_DELETED
    if args.yes and not many:
        return True
    if not sys.stdin.isatty():
        print(f'Удаляется больше {MANY_DELETED} файлов: запустите из консоли и подтвердите.' if many
              else 'Запуск не из консоли: для выкладки без вопроса нужен ключ -y.', file=sys.stderr)
        return False
    if many:
        print(f'ВНИМАНИЕ: с сайта будет удалено {len(deleted)} файлов. Проверьте, что папка {LOCAL} полная.')
    return input('Выложить? [y/N] ').strip().lower() in ('y', 'yes', 'д', 'да')


def apply(up, changed, deleted, sizes):
    """Загружает и удаляет; возвращает [(файл, ошибка)]."""
    failed, done_bytes, count = [], 0, 0
    total = sum(sizes[rel] for rel in changed)
    progress = cu.Progress(total + len(deleted),
                           fmt=lambda done, _: f'{cu.megabytes(min(done, total))} / {cu.megabytes(total)}')
    try:
        for n, rel in enumerate(changed, 1):
            sent = 0

            def sent_block(block):
                nonlocal sent
                sent += len(block)
                progress.update(min(done_bytes + sent, total + len(deleted) - 1), f'файл {n}/{len(changed)}')
            error = up.upload(rel, sent_block)
            if error:
                failed.append((rel, error))
            done_bytes += sizes[rel]
            progress.update(done_bytes, f'файл {n}/{len(changed)}')
            count += 1
            if count % SAVE_EVERY == 0:
                up.save()
            if up.ftp is None:                          # связи нет и после повторов
                break
        else:
            for n, rel in enumerate(deleted, 1):
                error = up.delete(rel)
                if error:
                    failed.append((rel, error))
                progress.update(total + n, f'удаление {n}/{len(deleted)}')
                if up.ftp is None:
                    break
    finally:                                            # и при Ctrl+C: выложенное не загружать второй раз
        error = up.save()
        if error:
            failed.append((STATE, error))
    return failed


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 usage='%(prog)s [-n] [-y] [--timeout S] [--retries N]')
    ap.add_argument('-n', '--dry-run', action='store_true', help='ничего не менять')
    ap.add_argument('-y', '--yes', action='store_true', help='не спрашивать подтверждение')
    ap.add_argument('--timeout', type=float, default=60)
    ap.add_argument('--retries', type=int, default=3)
    args = ap.parse_args()
    started = time.time()

    cfg = cu.read_ftp_config()
    cu.warn_if_not_ignored(cu.FTP_CONFIG)
    local = local_state()
    try:
        ftp = cu.ftp_connect(cfg, args.timeout)
        folder = posixpath.join(cfg['root'], FOLDER)
        if not cu.ftp_is_dir(ftp, folder):
            sys.exit(f'на FTP {cfg["host"]} нет папки {folder} (root в {os.path.basename(cu.FTP_CONFIG)})')
        server, note = server_state(ftp, cfg)
    except ftplib.all_errors as e:
        sys.exit(f'FTP {cfg["host"]}: {e}')
    if note:
        print(note)

    new = [rel for rel in local if rel not in server]
    replaced = [rel for rel in local if rel in server and server[rel]['sha256'] != local[rel]['sha256']]
    deleted = sorted(rel for rel in server if rel not in local)
    changed = sorted(new + replaced)
    sizes = {rel: local[rel]['size'] for rel in changed}
    show('Новые', new)
    show('Изменились', replaced)
    show('Удалить с сайта', deleted)
    print(f'На компьютере {len(local)} файлов, без изменений {len(local) - len(changed)}, '
          f'загрузить {len(changed)} ({cu.megabytes(sum(sizes.values()))}), удалить {len(deleted)}.')

    if args.dry_run:
        print('Пробный запуск: ничего не изменено.')
        return 0
    if not (changed or deleted):
        if note:                                        # первый запуск: сохранить список, пока он есть у деплоя
            error = Uploader(ftp, cfg, server, args).save()
            if error:
                sys.exit(f'не удалось сохранить список выложенного: {error}')
            print('Список выложенного сохранён на сервере.')
        print('Выкладывать нечего.')
        return 0
    if not confirmed(args, deleted):
        print('Ничего не изменено.')
        return 1

    try:                                                # пока ждали ответа, сервер мог закрыть соединение
        ftp.voidcmd('NOOP')
    except ftplib.all_errors:
        ftp.close()
        ftp = None
    failed = apply(Uploader(ftp, cfg, server, args), changed, deleted, sizes)
    for rel, error in failed:
        print(f'НЕ УДАЛОСЬ {rel}: {error}', file=sys.stderr)
    print(f'Готово за {cu.duration(time.time() - started)}.' if not failed
          else 'Выложено не всё. Запустите скрипт ещё раз: готовые файлы повторно не загружаются.')
    return 1 if failed else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        sys.exit('\nпрервано')
