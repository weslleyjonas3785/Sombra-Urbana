# -*- coding: utf-8 -*-
"""ROUBO 3b (rodar.ps1 roubo/3b_caixas.py -Editor -limite 300; rode depois de 3_becos.py): caixas eletronicos e caixas registradoras.
Apaga e refaz so a pasta 'Caixas' do Outliner. Registradora: em cima do balcao de toda loja, no lugar das notas soltas.
Caixa eletronico: os 4 do banco, dentro de algumas lojas e na fachada de outros lugares (procura parede livre, longe de onde os pedestres passam)."""
import json, math, os, random, sys, time
import unreal
A0 = os.path.dirname(os.path.abspath(__file__)); MAPA = os.path.join(os.path.dirname(A0), 'mapa'); sys.path.insert(0, MAPA)
import malha
import escala
if not globals().get('_PRONTO'):
    unreal.EditorLoadingAndSavingUtils.load_map('/Game/Mapa/Ilhas'); _t, _arq = time.time(), os.path.abspath(__file__)

    def _depois(dt):
        if time.time() - _t < 4: return
        unreal.unregister_slate_post_tick_callback(_h)
        import traceback
        try: exec(compile(open(_arq, encoding='utf-8').read(), _arq, 'exec'), dict(__file__=_arq, _PRONTO=True, __name__='caixas'))
        except SystemExit: pass
        except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
        if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
    _h = unreal.register_slate_post_tick_callback(_depois)
    raise SystemExit

random.seed(11); E = unreal.EditorAssetLibrary; AS = unreal.get_editor_subsystem(unreal.EditorActorSubsystem); log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
L = json.load(open(os.path.join(MAPA, 'layout.json'), encoding='utf-8')); OX, OY = L['tam'][0] / 2, L['tam'][1] / 2; VERM = {q['nome'] for q in L['bairros'] if q['cor'] == 'vermelho'}
V = lambda x, y, z: unreal.Vector((x - OX) * 100, (y - OY) * 100, z * 100)
A = lambda p: E.load_asset(p) or (_ for _ in ()).throw(AssertionError(p)); PM = '/Game/Roubo/Modelos/SM_'
mat = lambda n: A('/Game/Mapa/Materiais/' + {'vidro_loja': 'M_VidroLoja'}.get(n, 'MI_' + n))


# ------------------------------------------------ modelos (frente em -y, base em z=0)
def atm(aberto=False):
    M = malha.Malha(); M.caixa(0, 0, 0, .92, .9, .8, 'azul_claro'); M.caixa(0, .13, .8, .92, .64, .62, 'azul_claro'); M.caixa(0, 0, 1.42, .92, .9, .43, 'azul_claro'); M.caixa(0, -.455, 1.5, .8, .03, .27, 'luz', fundo=True)
    M.caixa(0, 0, 0, .96, .94, .09, 'escuro')
    for q in (-1, 1): M.caixa(q * .435, -.32, .8, .05, .27, .62, 'azul_claro')
    M.caixa(0, -.2, .98, .5, .04, .36, 'escuro', fundo=True); M.caixa(0, -.225, 1.02, .42, .02, .28, 'vidro' if aberto else 'luz', fundo=True)
    M.caixa(-.08, -.36, .8, .5, .2, .03, 'chapa')
    for i in range(3):
        for j in range(4): M.caixa(-.2 + i * .08, -.42 + j * .045, .83, .05, .03, .012, 'escuro')
    M.caixa(.3, -.24, 1.12, .12, .06, .03, 'cobre', fundo=True)
    if aberto:                          # porta de baixo arrombada, com as gavetas de notas
        M.caixa(0, -.455, .1, .74, .02, .64, 'escuro', fundo=True); M.caixa(-.55, -.62, .1, .05, .5, .64, 'chapa', yaw=0, fundo=True)
        for k in range(3): M.caixa(0, -.5, .14 + k * .2, .6, .1, .15, 'chapa', fundo=True); M.caixa(0, -.555, .17 + k * .2, .3, .02, .09, 'nota', fundo=True)
    else: M.caixa(0, -.46, .1, .74, .03, .64, 'chapa', fundo=True); M.caixa(.27, -.485, .38, .05, .03, .12, 'escuro', fundo=True); M.caixa(0, -.47, .74, .46, .05, .04, 'escuro', fundo=True)
    return M


def registradora(aberta=False):
    M = malha.Malha(); M.caixa(0, 0, 0, .56, .46, .16, 'escuro'); M.caixa(0, .06, .16, .54, .32, .1, 'chapa'); M.caixa(0, .15, .26, .42, .07, .24, 'escuro', fundo=True); M.caixa(0, .108, .29, .36, .02, .18, 'luz', fundo=True)
    for i in range(5):
        for j in range(3): M.caixa(-.18 + i * .07, -.06 + j * .06, .26, .05, .04, .015, 'branco')
    if aberta:
        M.caixa(0, -.36, .02, .5, .3, .1, 'chapa', fundo=True)
        for i in range(4): M.caixa(-.18 + i * .12, -.36, .12, .09, .2, .02, 'nota', fundo=True)
    else: M.caixa(0, -.235, .03, .48, .02, .1, 'chapa', fundo=True)
    return M


    M = malha.Malha(); M.cilindro(0, 0, -.16, .038, .2, 'vermelho', 14); M.cilindro(0, 0, .04, .02, .06, 'chapa', 10); M.viga((0, 0, .09), (0, -.16, .13), .022, 'cobre'); M.viga((0, -.16, .13), (0, -.27, .15), .016, 'luz'); return M


for n, m in (('caixa_eletronico', atm()), ('caixa_eletronico_aberto', atm(True)), ('registradora', registradora()), ('registradora_aberta', registradora(True))): malha.salvar(m, PM + n, mat, nanite=False)
_t = unreal.AssetImportTask(); _t.filename, _t.destination_path, _t.destination_name = os.path.join(A0, 'icone_itens.png'), '/Game/Roubo/Fx', 'T_Itens'; _t.automated = _t.replace_existing = True; _t.save = False
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([_t]); x = A('/Game/Roubo/Fx/T_Itens'); x.set_editor_property('compression_settings', unreal.TextureCompressionSettings.TC_EDITOR_ICON); x.set_editor_property('never_stream', True); E.save_loaded_asset(x, False)
log('modelos ok')
if os.environ.get('SO_MODELOS'): raise SystemExit

# ------------------------------------------------ nivel
AS.destroy_actors([a for a in AS.get_all_level_actors() if str(a.get_folder_path()).startswith('Caixas')])
atores = AS.get_all_level_actors(); CO = E.load_blueprint_class('/Game/Roubo/BP_Coisa'); mundo = unreal.get_editor_subsystem(unreal.UnrealEditorSubsystem).get_editor_world(); CH = unreal.TraceTypeQuery.TRACE_TYPE_QUERY1; SL = unreal.SystemLibrary; ND = unreal.DrawDebugTrace.NONE
rotas = [a.get_component_by_class(unreal.SplineComponent) for a in atores if 'RotaPedestre' in [str(t) for t in a.tags]]; coisas = [a for a in atores if a.get_class().get_name() == 'BP_Coisa_C']; gente = [a for a in atores if a.get_class().get_name() == 'BP_Pedestre_C']


class Local:
    def __init__(s, l): s.l = l; s.ca, s.sa = math.cos(l['ang']), math.sin(l['ang']); s.g = math.degrees(l['ang'])
    def v(s, x, y, z): x, y = escala.ida(s.l, x, y); return V(s.l['x'] + x * s.ca - y * s.sa, s.l['y'] + x * s.sa + y * s.ca, s.l['z'] + z)


def coisa(o, i, tipo, nome, m, p, giro, centro, valor, alarme=None):
    a = AS.spawn_actor_from_class(CO, p, unreal.Rotator(0, 0, o.g + giro), False); a.set_actor_label('%s %s' % (nome, o.l['nome'])); a.set_folder_path('Caixas'); c = next(q for q in a.get_components_by_class(unreal.StaticMeshComponent) if q.get_name() == 'Malha'); c.set_static_mesh(A(PM + m))
    for k, w in dict(Tipo=tipo, Nome=nome, Centro=centro, Valor=int(valor * escala.valor(o.l.get('bairro'))), Local=i, Alcance=230.0, **(dict(Alarme=alarme) if alarme else {})).items(): a.set_editor_property(k, w)
    return a


def raio(a, b): h = SL.line_trace_single(mundo, a, b, CH, True, gente, ND, True); return h.to_tuple()[4] if h else None
def cheio(c, meio, giro): return SL.box_trace_single(mundo, c, c + unreal.Vector(0, 0, 1), meio, unreal.Rotator(0, 0, giro), CH, False, gente, ND, True) is not None
def longe(p): return min((s.find_location_closest_to_world_location(p, unreal.SplineCoordinateSpace.WORLD) - p).length() for s in rotas) if rotas else 999


ndin = 0; feitos, falhas = [], []
for i, l in enumerate(L['locais']):
    o = Local(l); nome = '%s (%s)' % (l['nome'], l.get('bairro') or 'Orla')
    if l['tipo'] == 'loja':
        velho = [a for a in coisas if a.get_editor_property('Tipo') == 0 and a.get_editor_property('Nome') == 'Dinheiro' and (a.get_actor_location() - o.v(3.5, 2.55, 1.25)).length() < 45]
        for a in velho: coisas.remove(a)
        AS.destroy_actors(velho); coisa(o, i, 19, 'Caixa registradora', 'registradora', o.v(4.2, 2.6, 1.24), 180, o.v(4.2, 2.4, 1.45), random.randint(250, 800)); ndin += 1
    if l['tema'] == 'banco':
        al = next((a for a in coisas if a.get_editor_property('Tipo') == 1 and (a.get_actor_location() - o.v(7.4, 15.3, 2.5)).length() < 300), None)
        for k in range(4): coisa(o, i, 18, 'Caixa eletronico', 'caixa_eletronico', o.v(-14.06, -3.6 + 1.5 * k, 1.22), 90, o.v(-13.6, -3.6 + 1.5 * k, 2.2), random.randint(3500, 8000), al)
        feitos.append(nome + ' x4'); continue
    if l['tema'] == 'loterica':
        for y in (-3.2, -1.9, -.6): coisa(o, i, 18, 'Caixa eletronico', 'caixa_eletronico', o.v(-6.24, y, .12), 90, o.v(-5.79, y, 1.1), random.randint(2500, 6000))
        feitos.append(nome + ' x3'); continue
    if l['tema'] in ('bebida', 'farmacia', 'roupa', 'ferragem', 'burger', 'surf'):      # dentro da loja, encostado na parede
        for x, y, g, dx in ((-6.24, 3.1, 90, 1), (6.24, 3.1, -90, -1), (-6.24, -4.4, 90, 1), (6.24, -4.4, -90, -1)):
            if x > 0 and y > 0: continue            # atras do balcao
            if cheio(o.v(x + dx * .02, y, 1.1), unreal.Vector(42, 42, 85), o.g) or cheio(o.v(x + dx * 1.0, y, 1.1), unreal.Vector(35, 35, 80), o.g): continue
            coisa(o, i, 18, 'Caixa eletronico', 'caixa_eletronico', o.v(x, y, .12), g, o.v(x + dx * .45, y, 1.1), random.randint(2500, 6000)); feitos.append(nome + ' dentro'); break
        else: falhas.append(nome + ' dentro')
    elif l['tema'] != 'casa' and l['tipo'] != 'loja' or l['tema'] in ('pizza', 'lanche', 'joia', 'armas'):      # fachada
        for x in (6.45, -6.45, 5, -5, 8, -8, 10, -10, 3.5, -3.5, 12, -12):
            hs = [raio(o.v(x + d, -26, 1.5), o.v(x + d, 6, 1.5)) for d in (-.42, 0, .42)]
            if None in hs: continue
            ys = [escala.vinda(l, 0, q)[1] for q in [-(h.x - o.v(0, 0, 0).x) * o.sa / 100 + (h.y - o.v(0, 0, 0).y) * o.ca / 100 for h in hs]]
            if max(ys) - min(ys) > .04: continue
            y = min(ys) - .47 / escala.f(l); c = raio(o.v(x, y - .1, 1.4), o.v(x, y - .1, -2.5)); c2 = raio(o.v(x, y - 1.1, 1.4), o.v(x, y - 1.1, -2.5))
            if c is None or c2 is None or abs(c.z - c2.z) > 18: continue
            p = o.v(x, y, 0); p.z = c.z; meio = p + unreal.Vector(0, 0, 105)
            if longe(p) < 95 or cheio(meio + (o.v(0, -.04, 0) - o.v(0, 0, 0)), unreal.Vector(44, 42, 85), o.g) or cheio(meio + (o.v(0, -1.1, 0) - o.v(0, 0, 0)), unreal.Vector(35, 35, 75), o.g): continue
            if any(a.get_editor_property('Tipo') in (2, 5, 14) and (a.get_editor_property('Centro') - p).length() < 160 for a in coisas): continue
            coisa(o, i, 18, 'Caixa eletronico', 'caixa_eletronico', p, 0, p + unreal.Vector(0, 0, 100) + (o.v(0, -.45, 0) - o.v(0, 0, 0)), random.randint(2500, 6000)); feitos.append('%s fachada x %.1f' % (nome, x)); break
        else: falhas.append(nome + ' fachada')
log('registradoras', ndin); log('caixas eletronicos', len(feitos), feitos); log('sem lugar', falhas)
log('salvo', unreal.get_editor_subsystem(unreal.LevelEditorSubsystem).save_current_level())
