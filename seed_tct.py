#!/usr/bin/env python3
"""Seed do contador total_call_time.

Grava um valor em segundos no arquivo binario (little-endian), le de volta
para confirmar e imprime uma linha em formato fixo para o validador.

Codigos de saida:
    0 - gravado e conferido
    1 - gravou, mas a leitura de volta nao bateu
    2 - valor nao cabe na largura pedida
    3 - erro de I/O (permissao, caminho inexistente, etc)
"""

import argparse
import sys

DEFAULT_TIME = 7160
DEFAULT_WIDTH = 2
DEFAULT_TAG = 'TCT'


def save_file(fname, value, width):
    with open(fname, 'wb') as f:
        f.write(value.to_bytes(width, 'little'))


def load_file(fname):
    with open(fname, 'rb') as f:
        return int.from_bytes(f.read(), 'little')


def parse_args(argv):
    parser = argparse.ArgumentParser(
        description='Grava um valor em segundos no arquivo total_call_time.')
    parser.add_argument('path',
                        help='caminho do arquivo a gravar')
    parser.add_argument('-t', '--time', type=int, default=DEFAULT_TIME,
                        help='valor em segundos (padrao: %(default)s)')
    parser.add_argument('-w', '--width', type=int, default=DEFAULT_WIDTH,
                        help='largura do arquivo em bytes (padrao: %(default)s)')
    parser.add_argument('--tag', default=DEFAULT_TAG,
                        help='prefixo das linhas de saida (padrao: %(default)s)')
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)

    if args.time < 0:
        print('%s SEED_FAIL REASON=negative_value VALUE=%d'
              % (args.tag, args.time))
        return 2

    try:
        args.time.to_bytes(args.width, 'little')
    except OverflowError:
        print('%s SEED_FAIL REASON=overflow VALUE=%d BYTES=%d'
              % (args.tag, args.time, args.width))
        return 2

    try:
        save_file(args.path, args.time, args.width)
        readback = load_file(args.path)
    except OSError as e:
        print('%s SEED_FAIL REASON=io_error PATH=%s DETAIL=%s'
              % (args.tag, args.path, e.strerror))
        return 3

    if readback != args.time:
        print('%s SEED_FAIL REASON=readback_mismatch WROTE=%d READ=%d'
              % (args.tag, args.time, readback))
        return 1

    print('%s SEED_OK PATH=%s VALUE=%d BYTES=%d'
          % (args.tag, args.path, readback, args.width))
    return 0


if __name__ == '__main__':
    sys.exit(main())
