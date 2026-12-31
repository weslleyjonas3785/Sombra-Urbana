# -*- coding: utf-8 -*-
"""PUBLICAR: gera o .exe do jogo e sobe a atualizacao para o GitHub. Uso: Ferramentas\publicar.ps1 "o que mudou"
1 empacota o jogo (Unreal)  2 compara com a ultima versao publicada  3 envia so os pedacos novos numa release  4 envia o codigo e os documentos.
Quem ja tem o jogo recebe a atualizacao ao abrir o SombraUrbana.exe (Lancador.cs). Precisa do GitHub CLI (gh) com login feito.
Opcoes por variavel de ambiente: SO_MONTAR=1 (nao envia nada), PULA_EMPACOTAR=1 (usa o ultimo pacote)."""
import glob, gzip, hashlib, json, os, shutil, subprocess, sys, time, urllib.request
REPO = 'weslleyjonas3785/Sombra-Urbana'; A = os.path.dirname(os.path.abspath(__file__)); P = os.path.abspath(os.path.join(A, '..', '..')); UE = r'D:\unreal\UE_5.8'
S = os.path.join(P, 'Saved', 'Publicar'); PAC, ENV = os.path.join(S, 'pacote'), os.path.join(S, 'envio'); BLOCO = 64 << 20; nota = ' '.join(sys.argv[1:]) or 'Atualizacao'
def roda(*c, **k): print('>', ' '.join(map(str, c))[:200], flush=True); return subprocess.run(c, check=True, **k)
sha = lambda b: hashlib.sha256(b).hexdigest()
if not os.environ.get('PULA_EMPACOTAR'):
    shutil.rmtree(PAC, ignore_errors=True); os.makedirs(S, exist_ok=True)
    # sem Visual Studio so da para empacotar com os plugins que ja vem compilados: tira os outros so durante o empacotamento
    UP = os.path.join(P, 'JogoDeRoubar.uproject'); orig = open(UP, 'rb').read(); q = json.loads(orig.decode('utf-8-sig'))
    FICA = (); q['Plugins'] = [x for x in q['Plugins'] if x['Name'] in FICA]
    for c in subprocess.run(['tasklist', '/fi', 'imagename eq UnrealEditor.exe', '/fo', 'csv', '/nh'], capture_output=True, text=True, errors='replace').stdout.split('\n'):
        if 'UnrealEditor' in c: sys.exit('Feche a Unreal antes de publicar')
    # cache no D:: o Zen precisa do endereco real; pelo atalho do C: ele nao recria o registro do empacotamento (erro 500)
    _z = os.path.realpath(os.path.join(os.environ['LOCALAPPDATA'], 'UnrealEngine', 'Common', 'Zen', 'Data'))
    if os.path.isdir(_z): os.environ['UE-ZenDataPath'] = _z; print('cache Zen', _z, flush=True)
    try:
        open(UP, 'w', encoding='utf-8').write(json.dumps(q, indent=1))
        with open(os.path.join(S, 'empacotar.log'), 'w', encoding='utf-8') as l:
            r = subprocess.run(['cmd', '/c', UE + r'\Engine\Build\BatchFiles\RunUAT.bat', 'BuildCookRun', '-project=' + os.path.join(P, 'JogoDeRoubar.uproject'), '-noP4', '-utf8output', '-platform=Win64', '-clientconfig=Shipping', '-nocompile', '-nocompileeditor', '-installed', '-skipbuild', '-cook', '-map=/Game/Mapa/Ilhas', '-stage', '-pak', '-iostore', '-compressed', '-prereqs', '-nodebuginfo', '-archive', '-archivedirectory=' + PAC, '-unattended'], stdout=l, stderr=subprocess.STDOUT)
    finally: open(UP, 'wb').write(orig)
    if r.returncode: print(''.join(open(os.path.join(S, 'empacotar.log'), encoding='utf-8', errors='replace').readlines()[-40:])); sys.exit('empacotar falhou')
J = os.path.join(PAC, 'Windows'); assert glob.glob(J + '/*.exe'), 'sem .exe em ' + J
csc = r'C:\Windows\Microsoft.NET\Framework64\v4.0.30319\csc.exe'; shutil.rmtree(ENV, ignore_errors=True); os.makedirs(ENV); EXE = os.path.join(ENV, 'SombraUrbana.exe')
# o atualizador so e recompilado quando o codigo dele muda (compilar de novo mudaria o resumo a toa)
g, marca = os.path.join(S, 'SombraUrbana.exe'), os.path.join(S, 'lancador.sha'); m0 = sha(b''.join(open(os.path.join(A, x), 'rb').read() for x in ('Lancador.cs', 'fundo.jpg', 'icone.ico')))
if not os.path.exists(g) or not os.path.exists(marca) or open(marca).read() != m0:
    roda(csc, '/nologo', '/codepage:65001', '/target:winexe', '/optimize', '/out:' + g, '/win32icon:icone.ico', '/resource:fundo.jpg,fundo.jpg', '/r:System.Web.Extensions.dll', 'Lancador.cs', cwd=A); open(marca, 'w').write(m0)
shutil.copy(g, EXE)
try: velho = json.load(urllib.request.urlopen('https://github.com/%s/releases/latest/download/manifesto.json' % REPO, timeout=20))
except urllib.error.HTTPError as e:
    if e.code != 404: raise
    velho = dict(versao=0, arquivos=[])
v = velho['versao'] + 1; url = 'https://github.com/%s/releases/download/v%d/' % (REPO, v); tem = {(p['sha256'], p['bruto']): p for a in velho['arquivos'] for p in a['partes']}; L, novo = [], 0
for f in sorted(x for x in glob.glob(J + '/**/*', recursive=True) if os.path.isfile(x)):
    n = os.path.relpath(f, J).replace(os.sep, '/'); h, partes = hashlib.sha256(), []
    if os.path.basename(n).startswith('Manifest_') or n.endswith('.pdb'): continue
    with open(f, 'rb') as e:
        while True:
            b = e.read(BLOCO)
            if not b and partes: break
            h.update(b); k = (sha(b), len(b))
            if k not in tem:
                z = gzip.compress(b, 1); nome = 'dados_%s.gz' % k[0][:24]; open(os.path.join(ENV, nome), 'wb').write(z); tem[k] = dict(url=url + nome, tamanho=len(z), bruto=len(b), sha256=k[0]); novo += len(z)
            partes.append(tem[k])
            if len(b) < BLOCO: break
    L.append(dict(nome=n, sha256=h.hexdigest(), tamanho=os.path.getsize(f), partes=partes))
json.dump(dict(versao=v, data=time.strftime('%Y-%m-%d %H:%M'), nota=nota, lancador=dict(url=url + 'SombraUrbana.exe', sha256=sha(open(EXE, 'rb').read())), arquivos=L), open(os.path.join(ENV, 'manifesto.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('versao %d: %d arquivos, %.0f MB; %.0f MB novos para enviar' % (v, len(L), sum(a['tamanho'] for a in L) / 1e6, novo / 1e6))
if os.environ.get('SO_MONTAR'): sys.exit(0)
# ---- codigo e documentos (o .gitignore deixa de fora os assets da Epic, que nao podem ser publicados soltos)
if not os.path.isdir(os.path.join(P, '.git')): roda('git', 'init', '-b', 'main', cwd=P); roda('git', 'remote', 'add', 'origin', 'https://github.com/%s.git' % REPO, cwd=P)
u = json.loads(subprocess.run(['gh', 'api', 'user'], check=True, capture_output=True, text=True, encoding='utf-8').stdout); quem = ['-c', 'user.name=' + u['login'], '-c', 'user.email=%d+%s@users.noreply.github.com' % (u['id'], u['login'])]
# a Unreal grava sozinha um SecurityToken (testes de Android) no Config ao abrir: nunca vai para o repositorio publico
for f in glob.glob(P + '/Config/*.ini'):
    b = open(f, 'rb').read(); k = b''.join(l for l in b.splitlines(True) if not l.startswith(b'SecurityToken='))
    if k != b: open(f, 'wb').write(k); print('SecurityToken retirado de', f)
roda('git', 'add', '-A', cwd=P)
if subprocess.run(['git', 'diff', '--cached', '--quiet'], cwd=P).returncode: roda('git', *quem, 'commit', '-q', '-m', 'v%d: %s' % (v, nota), cwd=P)
roda('git', '-c', 'credential.helper=', '-c', 'credential.helper=!gh auth git-credential', 'push', '-u', 'origin', 'main', cwd=P)
# ---- release: primeiro rascunho com tudo dentro, depois publica (ninguem baixa pela metade)
roda('gh', 'release', 'create', 'v%d' % v, '-R', REPO, '--draft', '--target', 'main', '-t', 'Sombra Urbana v%d' % v, '-n', nota + '\n\nBaixe o **SombraUrbana.exe**, abra: ele instala o jogo, cria o atalho na área de trabalho e se atualiza sozinho.')
F = sorted(glob.glob(ENV + '/*'))
for i in range(0, len(F), 6): roda('gh', 'release', 'upload', 'v%d' % v, '-R', REPO, '--clobber', *F[i:i + 6])
roda('gh', 'release', 'edit', 'v%d' % v, '-R', REPO, '--draft=false', '--latest'); print('PUBLICADO: https://github.com/%s/releases/tag/v%d' % (REPO, v))