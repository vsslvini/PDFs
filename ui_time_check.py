#!/usr/bin/env python3
"""Mini projeto: validar um valor de tempo na UI com uiautomator2.

Ensaio pro teste de total call time, usando o cronometro do app Relogio como
cobaia. E o mesmo formato de problema: uma tela simples, um cabecalho, e uma
linha de texto com um tempo que precisa (a) existir na arvore, (b) nao estar
vazia, e (c) ter um valor coerente.

SETUP (uma vez):
    pip install uiautomator2
    adb devices                 # confirme que o device aparece
    python3 -m uiautomator2 init

USO:
    python3 ui_time_check.py dump
    python3 ui_time_check.py find
    python3 ui_time_check.py check --resource-id <id_que_o_find_achou>

Codigos de saida:
    0 - passou
    1 - falhou a asserca
    2 - erro de uso / device nao encontrado
"""

import argparse
import re
import sys
import time
import xml.etree.ElementTree as ET

TAG = 'UICHECK'

# Casa 12:34, 1:02:03, 00:59.8 e variantes.
TIME_RE = re.compile(r'^\d{1,2}:\d{2}(:\d{2})?([.,]\d+)?$')


def connect(serial):
    try:
        import uiautomator2 as u2
    except ImportError:
        print('%s FAIL REASON=missing_lib DETAIL=pip_install_uiautomator2' % TAG)
        sys.exit(2)
    try:
        return u2.connect(serial) if serial else u2.connect()
    except Exception as e:
        print('%s FAIL REASON=connect_error DETAIL=%s' % (TAG, e))
        sys.exit(2)


def to_seconds(text):
    """Converte 'hh:mm:ss' ou 'mm:ss' em segundos. None se nao der."""
    parts = text.replace(',', '.').split(':')
    try:
        parts = [float(p) for p in parts]
    except ValueError:
        return None
    if len(parts) == 2:
        return parts[0] * 60 + parts[1]
    if len(parts) == 3:
        return parts[0] * 3600 + parts[1] * 60 + parts[2]
    return None


# --- exercicio 1: olhar o que a tela expoe -------------------------------

def cmd_dump(device, args):
    xml = device.dump_hierarchy()
    with open(args.out_xml, 'w', encoding='utf-8') as f:
        f.write(xml)
    device.screenshot(args.out_png)
    print('%s DUMP_OK XML=%s PNG=%s BYTES=%d'
          % (TAG, args.out_xml, args.out_png, len(xml)))
    return 0


# --- exercicio 2: achar o elemento do tempo ------------------------------

def cmd_find(device, args):
    """Varre a arvore e lista todo no cujo texto parece um tempo.

    E assim que voce descobre o seletor: nao adivinhando, e sim olhando o
    que a tela realmente expoe.
    """
    root = ET.fromstring(device.dump_hierarchy())
    found = 0
    for node in root.iter('node'):
        text = (node.get('text') or '').strip()
        if not TIME_RE.match(text):
            continue
        found += 1
        print('%s CANDIDATE TEXT=%r ID=%r CLASS=%r DESC=%r PKG=%r'
              % (TAG, text, node.get('resource-id'), node.get('class'),
                 node.get('content-desc'), node.get('package')))
    if not found:
        print('%s FIND_EMPTY REASON=nenhum_texto_com_cara_de_tempo' % TAG)
        print('  -> ou a tela nao esta aberta, ou o texto e desenhado '
              '(caso de OCR)')
        return 1
    print('%s FIND_OK COUNT=%d' % (TAG, found))
    return 0


# --- exercicio 3: as tres assercoes --------------------------------------

def cmd_check(device, args):
    selector = {}
    if args.resource_id:
        selector['resourceId'] = args.resource_id
    if args.description:
        selector['description'] = args.description
    if not selector:
        print('%s FAIL REASON=sem_seletor DETAIL=use_--resource-id_ou_'
              '--description' % TAG)
        return 2

    # Asserca 1: a tela abriu e o elemento apareceu.
    element = device(**selector)
    if not element.wait(timeout=args.timeout):
        print('%s FAIL ASSERT=1 REASON=elemento_ausente SELECTOR=%s'
              % (TAG, selector))
        return 1

    # Asserca 2: tem texto de verdade, nao string vazia.
    text = (element.get_text() or '').strip()
    if not text:
        print('%s FAIL ASSERT=2 REASON=texto_vazio' % TAG)
        return 1

    seconds = to_seconds(text)
    if seconds is None:
        print('%s FAIL ASSERT=2 REASON=formato_inesperado TEXT=%r'
              % (TAG, text))
        return 1
    print('%s READ TEXT=%r SECONDS=%.1f' % (TAG, text, seconds))

    # Asserca 3: o valor bate com o esperado.
    if args.expect is not None:
        if abs(seconds - args.expect) > args.tolerance:
            print('%s FAIL ASSERT=3 REASON=valor_divergente READ=%.1f '
                  'EXPECTED=%.1f TOL=%.1f'
                  % (TAG, seconds, args.expect, args.tolerance))
            return 1
    elif args.expect_increasing:
        time.sleep(args.interval)
        text2 = (element.get_text() or '').strip()
        seconds2 = to_seconds(text2)
        if seconds2 is None or seconds2 <= seconds:
            print('%s FAIL ASSERT=3 REASON=nao_avancou FIRST=%r SECOND=%r'
                  % (TAG, text, text2))
            return 1
        print('%s READ_AGAIN TEXT=%r SECONDS=%.1f' % (TAG, text2, seconds2))

    device.screenshot(args.out_png)
    print('%s PASS TEXT=%r EVIDENCE=%s' % (TAG, text, args.out_png))
    return 0


def parse_args(argv):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument('--serial', help='serial do device (opcional)')
    sub = parser.add_subparsers(dest='command', required=True)

    p_dump = sub.add_parser('dump', help='salva a arvore e um screenshot')
    p_dump.add_argument('--out-xml', default='dump.xml')
    p_dump.add_argument('--out-png', default='tela.png')
    p_dump.set_defaults(func=cmd_dump)

    p_find = sub.add_parser('find', help='lista nos com cara de tempo')
    p_find.set_defaults(func=cmd_find)

    p_check = sub.add_parser('check', help='roda as tres assercoes')
    p_check.add_argument('--resource-id')
    p_check.add_argument('--description')
    p_check.add_argument('--expect', type=float,
                         help='valor esperado em segundos')
    p_check.add_argument('--tolerance', type=float, default=1.0)
    p_check.add_argument('--expect-increasing', action='store_true',
                         help='confere se o valor avanca com o tempo')
    p_check.add_argument('--interval', type=float, default=3.0)
    p_check.add_argument('--timeout', type=float, default=5.0)
    p_check.add_argument('--out-png', default='evidencia.png')
    p_check.set_defaults(func=cmd_check)

    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    device = connect(args.serial)
    return args.func(device, args)


if __name__ == '__main__':
    sys.exit(main())
