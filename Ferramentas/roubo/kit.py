# -*- coding: utf-8 -*-
"""KIT: transforma os arquivos .bp desta pasta em Blueprints da Unreal. Usado por 2_blueprints.py.

Formato de um .bp
  classe BP_Nome : /Game/... ou Actor/HUD/Character...      (pai)
  var Nome tipo = valor          tipos: bool int float string Vector Rotator, BP_Outro, classe da Unreal (StaticMesh...). [] no fim = lista
  teclas E=E Tiro=LeftMouseButton    cria sE (segurada) aE (apertou agora) tE (teste finge apertar) e a funcao LeTeclas
  comp Nome ClasseDoComponente [pai=OutroComponente]
  fn Nome (a:int b:BP_Outro) -> r:bool       declara a funcao (o corpo vem depois da linha ---)
  ---
  (event EventTick (DeltaSeconds) ...)   (fn Nome (a b) ...)
Atalhos no corpo
  G.X le e S.X grava uma variavel daqui             (S.Vida 3)
  @BP_Ladrao.X  le a variavel X de outro Blueprint   (@BP_Ladrao.Vida alvo)
  @BP_Ladrao=X  grava                                (@BP_Ladrao=Vida 3 alvo)
  @BP_Ladrao!F  chama a funcao F de outro            (@BP_Ladrao!Ferir alvo 10)
  !F            chama uma funcao daqui               (!Ferir 10)
  $loc $dist $vec...    nomes curtos dos nos mais usados (lista CURTO abaixo); (cat a b c) junta textos; (num x) numero em texto
  {som:nome} vira o caminho do som; {obj:/Game/a/B} vira "/Game/a/B.B"; {cls:/Game/a/B} vira "/Game/a/B.B_C"
"""
import hashlib, json, os, re, time, unreal
from editor_toolset.toolsets.blueprint import BlueprintTools as B, ContainerType
from editor_toolset.toolsets import blueprint as _bt, blueprint_dsl as D
E = unreal.EditorAssetLibrary
CURTO = dict(loc='Transformation|GetActorLocation', dist='Transformation|GetDistanceTo', fwd='Transformation|GetActorForwardVector', right='Transformation|GetActorRightVector', vec='Math|Vector|MakeVector', vd='Math|Vector|Distance(Vector)', norm='Math|Vector|Normalize', dot='Math|Vector|DotProduct', tam='Math|Vector|VectorLength',
             get='Utilities|Array|Get(acopy)', set='Utilities|Array|SetArrayElem', add='Utilities|Array|Add', len='Utilities|Array|Length', clear='Utilities|Array|Clear', snd='Audio|PlaySoundatLocation', snd2='Audio|PlaySound2D', rf='Math|Random|RandomFloatInRange', ri='Math|Random|RandomIntegerInRange',
             abs='Math|Float|Absolute(Float)', min='Math|Float|Min(Float)', max='Math|Float|Max(Float)', clamp='Math|Float|Clamp(Float)', play='Components|Animation|PlayAnimation', vis='Rendering|SetVisibility', f='Math|Conversions|ToFloat(Integer)', i='Math|Float|Truncate', rot='Math|Rotator|MakeRotator', hit='Collision|BreakHitResult',
             line='Collision|LineTraceByChannel', num='Utilities|String|ToString(Integer)', agora='Utilities|Time|GetGameTimeinSeconds', eq='Utilities|String|EqualExactly(String)', go='Transformation|SetActorLocation', ligasom='Audio|Components|Audio|Play', parasom='Audio|Components|Audio|Stop', poesom='Audio|Components|Audio|SetSound', vol='Direto|Volume',
             tag='Actor|GetAllActorsWithTag', todos='Actor|GetAllActorsOfClass', lerp='Math|Float|Lerp', aprox='Math|Interpolation|FInterpTo', reto='Math|Interpolation|FInterpToConstant', arr='Utilities|Array|MakeArray', tipoobj='Utilities|Enum|LiteralenumEObjectTypeQuery', tick='Actor|Tick|SetActorTickEnabled', some='Rendering|SetActorHiddenInGame', col='Collision|SetActorEnableCollision')
# nos cujo nome e repetido na Unreal: chamados direto pela funcao
DIRETO = {'Direto|Captura': '/Script/Engine.SceneCaptureComponent2D:CaptureScene', 'Direto|Volume': '/Script/Engine.AudioComponent:SetVolumeMultiplier', 'Direto|MPC': '/Script/Engine.KismetMaterialLibrary:SetScalarParameterValue', 'Direto|MID': '/Script/Engine.KismetMaterialLibrary:CreateDynamicMaterialInstance', 'Direto|MIDP': '/Script/Engine.MaterialInstanceDynamic:SetScalarParameterValue', 'Direto|MIDC': '/Script/Engine.MaterialInstanceDynamic:K2_CopyMaterialInstanceParameters', 'Direto|Dado': '/Script/Engine.PrimitiveComponent:SetCustomPrimitiveDataFloat', 'Direto|Base': '/Script/Engine.MaterialInterface:GetBaseMaterial'}
# acelera: a lista de nos disponiveis e a mesma para todas as funcoes de um Blueprint
_C = _bt._BlueprintCache; _get0 = _C.get.__func__; _can0 = _C.canonicalize.__func__; _lista, _nome = {}, {}


def _chave(g): return g.get_path_name().split(':')[0], g.get_name() == 'EventGraph'


def _get(cls, g):
    k = _chave(g)
    if k not in _lista: _lista[k] = _get0(cls, g)
    return _lista[k]


def _can(cls, g, t):
    if t in DIRETO: return t
    k = _chave(g) + (t.lower(),)
    if k not in _nome: _nome[k] = _can0(cls, g, t)
    return _nome[k]


_C.get = classmethod(_get); _C.canonicalize = classmethod(_can)


class Tradutor(D.Transpiler):
    def _process_switch(s, form, bindings, ctx):          # completa os casos que faltam: (:0) (:1) ...
        n = [int(str(c[0])[1:]) for c in form[3:] if str(c[0])[1:].isdigit()]
        pad = next((c[1:] for c in form[3:] if str(c[0]) == ':Default'), [])
        super()._process_switch(form[:3] + [[D.Symbol(':%d' % k)] + pad for k in range(max(n, default=-1)) if k not in n] + form[3:], bindings, ctx)


_vars, _fun = {}, {}


def cria_no(g, t, pos):
    """cria um no pelo caminho rapido (variavel ou funcao ja conhecida); so procura pelo nome na primeira vez"""
    ed = unreal.BlueprintGraphEditor.get_graph_editor(g); bp = unreal.Blueprint.cast(g.get_outer()); k = bp.get_path_name(); n = None
    if k not in _vars: _vars[k] = {str(v).lower(): str(v) for v in B.list_variables(bp)}
    u = t.split('|')[-1]
    if t in DIRETO: n = ed.add_call_function_node(DIRETO[t])
    elif t.startswith('Variables|') and u[3:].lower() in _vars[k]: n = (ed.add_get_member_variable_node if u[:3] == 'Get' else ed.add_set_member_variable_node)(_vars[k][u[3:].lower()])
    elif (k, t) in _fun: n = ed.add_call_function_node(_fun[k, t])
    if not n:
        n = B.create_node(g, t, pos)
        if n and type(n) is unreal.K2Node_CallFunction:
            try:
                r = n.get_editor_property('function_reference'); p = r.get_editor_property('member_parent')
                if p: _fun[k, t] = p.get_path_name() + ':' + str(r.get_editor_property('member_name'))
            except Exception: pass
    if not n: raise RuntimeError('no desconhecido: ' + t)
    n.set_node_pos(pos); return n


def traduz(g, texto):
    Tradutor(g, cria_no, B.connect_pins, B._get_node_info, B.set_pin_value, lambda x: B.find_nodes(x), delete_node_fn=B.delete_node, find_node_types_fn=lambda f: B.find_node_types(g, f)).transpile(texto)


def junta(d):
    """(cat a b c) -> (Append a (Append b c))"""
    while '(cat ' in d:
        i = d.rindex('(cat '); p, n, asp, ini, args = i + 5, 0, False, None, []; j = p
        while True:
            c = d[j]
            if c == '"': asp = not asp
            if not asp:
                if c == '(': n += 1
                if (c.isspace() or c == ')') and n == 0 and ini is not None: args.append(d[ini:j]); ini = None
                if c == ')':
                    if n == 0: break
                    n -= 1; j += 1
                    if n == 0: args.append(d[ini:j]); ini = None
                    continue
            if ini is None and not c.isspace(): ini = j
            j += 1
        r = args[-1]
        for a in args[-2::-1]: r = '(Utilities|String|Append %s %s)' % (a, r)
        d = d[:i] + r + d[j + 1:]
    return d


SO = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem); FL = unreal.SubobjectDataBlueprintFunctionLibrary
BASICOS = ('Transform', 'bool', 'int', 'float', 'string', 'Vector', 'Rotator', 'name', 'LinearColor')
log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
feitos = {}
MEMO = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Saved', 'roubo_feito_')      # o que ja foi escrito, para refazer so o que mudou (apague para refazer tudo)


def classe(n):
    if n in feitos: return feitos[n].generated_class()
    if n.startswith('/'): return E.load_blueprint_class(n)
    return getattr(unreal, n).static_class()


class BP:
    def __init__(s, arq, trocas={}):
        t = open(arq, encoding='utf-8').read() + '\n'
        for a, b in trocas.items(): t = t.replace('%' + a + '%', b)
        cab, s.corpo = t.split('\n---\n', 1); s.vars, s.comps, s.fns = [], [], []; s.pasta = '/Game/Roubo'
        for l in cab.split('\n'):
            l = l.split(' ;;')[0].strip()
            if not l or l.startswith(';;'): continue
            k, r = l.split(None, 1)
            if k == 'classe': s.nome, s.pai = [x.strip() for x in r.split(':')]
            elif k == 'pasta': s.pasta = r
            elif k == 'teclas':
                ts = [x.split('=') for x in r.split()]; s.vars += [(p + n, 'bool', False, '') for n, _ in ts for p in 'sat']
                s.corpo += '\n(fn LeTeclas ()\n' + '\n'.join('  (bind h%s (or (Game|Player|IsInputKeyDown G.PC "%s") G.t%s))\n  (S.a%s (and h%s (not G.s%s)))\n  (S.s%s h%s)' % (n, c, n, n, n, n, n, n) for n, c in ts) + ')'
                s.corpo += '\n\n(fn Finge (k v)\n' + '\n'.join('  (if (== k %d) (S.t%s v))' % (i, n) for i, (n, c) in enumerate(ts)) + ')'      # usada so pelos testes
            elif k == 'var': d, _, v = r.partition('='); n, t = d.split(); s.vars.append((n, t.replace('[]', ''), '[]' in t, v.strip()))
            elif k == 'comp': p = r.split(); s.comps.append((p[0], p[1], dict(x.split('=') for x in p[2:]).get('pai')))
            elif k == 'fn':
                m = re.match(r'(\w+)\s*\(([^)]*)\)\s*(?:->\s*(.*))?$', r); f = lambda q: [tuple(x.split(':')) for x in (q or '').split()]; s.fns.append((m[1], f(m[2]), f(m[3])))
            else: raise ValueError(l)

    def cria(s):
        p = s.pasta + '/' + s.nome
        s.novo = not E.does_asset_exist(p)
        s.b = B.create(s.pasta, s.nome, classe(s.pai)) if s.novo else E.load_asset(p); feitos[s.nome] = s.b

    def declara(s):
        ja = {str(v) for v in B.list_variables(s.b)}
        for n, t, lista, v in s.vars:
            if n in ja: continue
            k = ContainerType.ARRAY if lista else None
            if t in BASICOS: B.add_variable(s.b, n, t, None, k)
            else: B.add_object_variable(s.b, n, classe(t), None, k)
            B.set_variable_instance_editable(s.b, n, True)
        hs = {}
        for h in SO.k2_gather_subobject_data_for_blueprint(s.b):
            o = FL.get_object(SO.k2_find_subobject_data_from_handle(h))
            if o: hs.setdefault(o.get_name().replace('_GEN_VARIABLE', ''), h)
        s.modelo = {}
        for n, c, pai in s.comps:
            if n not in hs:
                p = unreal.AddNewSubobjectParams(); raiz = SO.k2_gather_subobject_data_for_blueprint(s.b)[0]
                p.set_editor_property('parent_handle', hs[pai] if pai else raiz); p.set_editor_property('new_class', getattr(unreal, c)); p.set_editor_property('blueprint_context', s.b)
                h, erro = SO.add_new_subobject(p); SO.rename_subobject(h, unreal.Text(n)); hs[n] = h
            s.modelo[n] = FL.get_object(SO.k2_find_subobject_data_from_handle(hs[n]))
        for n, ent, sai in s.fns:
            novo = n not in [g.get_name() for g in B.list_graphs(s.b)]
            g = B.add_function_graph(s.b, n)
            if novo:
                for pars, inp in ((ent, True), (sai, False)):
                    for a, t in pars:
                        k = ContainerType.ARRAY if '[]' in t else None; t = t.replace('[]', '')
                        if t in BASICOS: B.add_function_param(g, a, t, inp, k)
                        else: B.add_object_function_param(g, a, classe(t), inp, k)
        B.compile_blueprint(s.b); [_lista.pop(k, None) for k in list(_lista) if k[0] == s.b.get_path_name()]

    def padroes(s):
        o = unreal.get_default_object(s.b.generated_class())
        for n, t, lista, v in s.vars:
            if not v: continue
            conv = dict(bool=lambda x: x == 'true', int=int, float=float, string=lambda x: x.strip('"')).get(t, lambda x: E.load_asset(x))
            o.set_editor_property(n, [conv(x.strip()) for x in v.split('|')] if lista else conv(v))

    def macros(s, g, d):
        ids = {}

        def acha(nome, var):
            k = (nome, var)
            if k not in ids:
                a = [x for x in B.find_node_types(g, nome) if x.split('|')[-1].replace(' ', '').lower() == nome.lower() and (not var or x.startswith('Variables|'))]
                if not var: a = [x for x in a if not x.startswith('AddEvent')]
                a.sort(key=lambda x: (not x.startswith('Variables|Default') if var else not x.startswith(('CallFunction', nome)), len(x)))
                assert a, '%s: sem no para %s' % (s.nome, nome); ids[k] = a[0]
            return ids[k]
        cor = r'"\(R=([\d.]+),G=([\d.]+),B=([\d.]+),A=([\d.]+)\)"'; mk = '(Math|Color|MakeColor %s %s %s %s)'     # cor dentro de select vira no
        d = re.sub(cor + ' ' + cor, lambda m: (mk + ' ' + mk) % m.groups(), d)
        d = re.sub(r'\$(\w+)', lambda m: CURTO[m[1]], junta(d.replace('(num ', '($num ')))
        d = re.sub(r'\{som:(\w+)\}', r'"/Game/Roubo/Sons/\1.\1"', d); d = re.sub(r'\{obj:([\w/]+/)(\w+)\}', r'"\1\2.\2"', d); d = re.sub(r'\{cls:([\w/]+/)(\w+)\}', r'"\1\2.\2_C"', d)
        d = d.replace('(% ', '(Math|Integer|%(Integer) ')
        d = re.sub(r'@%s!(\w+)' % s.nome, lambda m: acha(m[1], False), d); d = re.sub(r'@%s\.(\w+)' % s.nome, lambda m: acha('Get' + m[1], True), d); d = re.sub(r'@%s=(\w+)' % s.nome, lambda m: acha('Set' + m[1], True), d)
        q = lambda c: 'Class|' + c.replace('_', '')
        d = re.sub(r'@(BP_\w+)\.(\w+)', lambda m: '%s|Get%s' % (q(m[1]), m[2]), d); d = re.sub(r'@(BP_\w+)=(\w+)', lambda m: '%s|Set%s' % (q(m[1]), m[2]), d); d = re.sub(r'@(BP_\w+)!(\w+)', lambda m: '%s|%s' % (q(m[1]), m[2]), d)
        d = re.sub(r'(?<=\()!(\w+)', lambda m: acha(m[1], False) + ' self', d)
        return re.sub(r'\b([GS])\.(\w+)', lambda m: '(%s)' % acha('Get' + m[2], True) if m[1] == 'G' else acha('Set' + m[2], True), d)

    def escreve(s):
        formas, n, ini, asp, com = [], 0, None, False, False
        for i, c in enumerate(s.corpo):         # separa cada (event ...) e (fn ...)
            if com: com = c != '\n'; continue
            if c == '"': asp = not asp
            if asp: continue
            if c == ';': com = True
            elif c == '(':
                if n == 0: ini = i
                n += 1
            elif c == ')':
                n -= 1
                if n == 0: formas.append(s.corpo[ini:i + 1])
        assert n == 0, '%s: %d parenteses sobrando' % (s.nome, n)
        ev = [f for f in formas if f.startswith('(event')]; tot = 0; erros = []
        arq = MEMO + s.nome + '.json'; memo = json.load(open(arq)) if os.path.exists(arq) and not s.novo else {}; h = lambda x: hashlib.md5(x.encode()).hexdigest()
        for f in formas:
            if f.startswith('(fn'):
                nome = f.split()[1]; g = B.get_graph(s.b, nome)
                if memo.get(nome) == h(f): continue
                t0 = time.time()
                if memo.get(nome):         # apaga os nos da versao antiga (sem isto eles ficam soltos na funcao e cada compilacao demora mais)
                    [B.delete_node(x) for x in B.find_nodes(g, '') if x.get_class().get_name() not in ('K2Node_FunctionEntry', 'K2Node_FunctionResult')]
                try: traduz(g, s.macros(g, f)); n = len(B.find_nodes(g, '')); tot += n; memo[nome] = h(f); log('  %s.%s %d nos %.1fs' % (s.nome, nome, n, time.time() - t0))
                except Exception as e: erros.append('%s: %s' % (nome, str(e.__context__ or e)[:700]))
        if ev and memo.get('ev') != h(''.join(ev)):
            g = B.get_graph(s.b, 'EventGraph')
            for x in B.find_nodes(g, ''): B.delete_node(x)
            try: traduz(g, s.macros(g, '\n'.join(ev))); tot += len(B.find_nodes(g, '')); memo['ev'] = h(''.join(ev))
            except Exception as e: erros.append('EventGraph: ' + str(e.__context__ or e)[:700])
        for e in erros: log('ERRO', s.nome, e.replace('\n', ' ~ '))
        B.compile_blueprint(s.b); s.padroes(); E.save_loaded_asset(s.b, False); json.dump(memo, open(arq, 'w')); log(s.nome, 'COM ERROS' if erros else 'ok', 'nos:', tot)
