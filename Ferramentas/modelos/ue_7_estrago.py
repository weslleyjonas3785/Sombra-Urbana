# -*- coding: utf-8 -*-
"""MODELOS 7 (rodar.ps1 modelos/ue_7_estrago.py -Editor): carro batido. M_ModeloBatido e M_ModeloVidroBatido sao copias de M_Modelo e M_ModeloVidro
com amassado (move os vertices), risco, ferrugem de batida, fuligem e vidro trincado. Quem usa: `Estrago` em roubo/viatura.bp, que troca o material do carro ferido por uma copia
com os mesmos parametros. Numeros por peca (custom primitive data): 0 = estrago (0 novo, 1 destruido), 1 a 3 = onde a peca fica no carro (cm), 4 = queimado (0 ou 1).
Rode de novo depois de ue_3_materiais.py, se ele refizer os materiais-mae."""
import os, traceback, unreal
E = unreal.EditorAssetLibrary; ML = unreal.MaterialEditingLibrary; MP = unreal.MaterialProperty; B = '/Game/Modelos/Base/'; log = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
RUIDO = """struct Est {
 float h(float3 p){ p = frac(p * .3183099 + .1); p *= 17.0; return frac(p.x * p.y * p.z * (p.x + p.y + p.z)); }
 float v(float3 x){ float3 i = floor(x), f = frac(x); f = f * f * (3.0 - 2.0 * f);
  return lerp(lerp(lerp(h(i), h(i + float3(1,0,0)), f.x), lerp(h(i + float3(0,1,0)), h(i + float3(1,1,0)), f.x), f.y), lerp(lerp(h(i + float3(0,0,1)), h(i + float3(1,0,1)), f.x), lerp(h(i + float3(0,1,1)), h(i + float3(1,1,1)), f.x), f.y), f.z); }
 float fundo(float3 p, float d){ float a = v(p * .031 + 3.1), b = v(p * .075 + 9.0); float m = smoothstep(.74 - .34 * d, .96 - .34 * d, a * .75 + b * .25 + .08);
  float frente = saturate((abs(p.x) - 95.0) / 90.0); float r = m * d * (9.0 + 7.0 * frente) + (b - .35) * d * d * 3.5; r += (.5 + .5 * sin(p.x * .16 + b * 5.0)) * 4.0 * saturate((p.x - 85.0) / 40.0) * saturate(d * 2.0 - 1.0);
  return r * lerp(1.0, .22, saturate((p.z - 92.0) / 25.0)) * saturate((p.z - 12.0) / 18.0); }
}; Est e; """
MOVE = RUIDO + """if (D < .02) return float3(0,0,0); float3 c = float3(P.x * .22, P.y, (P.z - 55.0) * .45); return -c / (length(c) + 14.0) * e.fundo(P, D);"""
# x,y,z = inclinacao do amassado (para a normal); w livre
INCLINA = RUIDO + """if (D < .02) return float3(0,0,0); float s = 1.5; float o = e.fundo(P, D); return float3(e.fundo(P + float3(s,0,0), D) - o, e.fundo(P + float3(0,s,0), D) - o, e.fundo(P + float3(0,0,s), D) - o) / s * .8;"""
# x = risco ate o metal, y = tinta fosca/suja, z = fuligem
MARCA = RUIDO + """if (D < .02 && Q < .5) return float3(0,0,0); float zona = e.v(P * .034 + 21.0); float z1 = smoothstep(.80 - .62 * D, .92 - .55 * D, zona + .12);
 float a = e.v(float3(P.x * .045, P.y * .7, P.z * 1.35) + 5.0), b = e.v(float3(P.x * .5 + P.z * .35, P.y * .6, P.z * .9 - P.x * .3) + 40.0), c = e.v(P * .9 + 60.0);
 float r = max(1.0 - smoothstep(.0, .045, abs(a - .5)), (1.0 - smoothstep(.0, .035, abs(b - .5))) * step(.35, D)); r = max(r, smoothstep(.66, .74, c) * smoothstep(1.5, 6.0, e.fundo(P, D)));
 float f = saturate((D - .5) * 2.0) * smoothstep(.75 - .5 * D, 1.05 - .5 * D, e.v(P * .022 + 70.0) * .7 + saturate((P.x + 20.0) / 220.0) * .45 + .05); f = max(f, Q * (.86 + .14 * c)); return float3(r * z1, saturate(D * .8 * (.4 + zona)), f);"""
# trinca do vidro: teia de aranha em volta de alguns pontos; x = linha, y = esbranquicado
TRINCA = RUIDO + """if (D < .12) return float3(0,0,0); float3 g = P * .021 + 7.0; float3 i = floor(g); float best = 9.0; float3 bc = 0;
 for (int x = -1; x <= 1; x++) for (int y = -1; y <= 1; y++) for (int z = -1; z <= 1; z++) { float3 q = i + float3(x,y,z); float3 k = q + .2 + .6 * float3(e.h(q + 1.3), e.h(q + 7.7), e.h(q + 4.1)); if (e.h(q + 11.0) < D * 1.15) { float l = length(k - g); if (l < best) { best = l; bc = k; } } }
 float R = .25 + .95 * D; float m = 1.0 - smoothstep(R * .55, R, best); float3 v = (g - bc); float t = atan2(v.z, v.x + v.y); float n = e.v(P * .16) * .55; float raio = abs(frac((t + n) * 1.75) - .5) * best; float anel = abs(frac(best * 5.0 + n * 1.2) - .5);
 float l1 = 1.0 - smoothstep(.004, .016, raio), l2 = (1.0 - smoothstep(.02, .07, anel)) * step(.4, e.v(P * .22 + 3.0)); return float3(saturate(max(l1, l2) * m + (1.0 - smoothstep(.03, .07, best))), m * D * .35, 0);"""


def faz(mae, novo, vidro):
    p = B + novo
    if E.does_asset_exist(p): E.delete_asset(p)
    m = E.duplicate_asset(B + mae, p); y = [0]
    def ex(c, **k):
        y[0] += 170; x = ML.create_material_expression(m, getattr(unreal, 'MaterialExpression' + c), -350 - 420 * (y[0] // 1700), 1300 + y[0] % 1700); [x.set_editor_property(a, b) for a, b in k.items()]; return x
    def liga(a, b, i, o=''): assert ML.connect_material_expressions(a, o, b, i), (a.get_name(), b.get_name(), i)
    def cpd(i): return ex('ScalarParameter', parameter_name='Dado%d' % i, default_value=0.0, use_custom_primitive_data=True, primitive_data_index=i)
    def conta(cod, ent, nome):
        c = ex('Custom', code=cod, output_type=unreal.CustomMaterialOutputType.CMOT_FLOAT3, description=nome); l = []
        for k in ent: q = unreal.CustomInput(); q.set_editor_property('input_name', k); l.append(q)
        c.set_editor_property('inputs', l); [liga(v, c, k) for k, v in ent.items()]; return c
    def parte(a, ch): x = ex('ComponentMask', r=ch == 'r', g=ch == 'g', b=ch == 'b', a=False); liga(a, x, ''); return x
    def mist(a, oa, b, t): x = ex('LinearInterpolate'); liga(a, x, 'A', oa); liga(b, x, 'B'); liga(t, x, 'Alpha'); return x
    num = lambda v: ex('Constant', r=v); era = lambda q: (ML.get_material_property_input_node(m, q), ML.get_material_property_input_node_output_name(m, q))
    w = ex('LocalPosition', included_offsets=unreal.PositionIncludedOffsets.EXCLUDE_OFFSETS, local_origin=unreal.LocalPositionOrigin.PRIMITIVE); a1 = ex('AppendVector'); a2 = ex('AppendVector'); liga(cpd(1), a1, 'A'); liga(cpd(2), a1, 'B'); liga(a1, a2, 'A'); liga(cpd(3), a2, 'B'); P = ex('Add'); liga(w, P, 'A'); liga(a2, P, 'B'); D, Q = cpd(0), cpd(4)
    mv = conta(MOVE, dict(P=P, D=D), 'Amassado'); tv = ex('TransformVector' if hasattr(unreal, 'MaterialExpressionTransformVector') else 'Transform', transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_WORLD); liga(mv, tv, ''); assert ML.connect_material_property(tv, '', MP.MP_WORLD_POSITION_OFFSET)
    ic = conta(INCLINA, dict(P=P, D=D), 'Inclinacao'); ti = ex('Transform', transform_source_type=unreal.MaterialVectorCoordTransformSource.TRANSFORMSOURCE_LOCAL, transform_type=unreal.MaterialVectorCoordTransform.TRANSFORM_TANGENT); liga(ic, ti, '')
    n0, on = era(MP.MP_NORMAL); mk = ex('Multiply'); liga(ti, mk, 'A'); liga(ex('Constant3Vector', constant=unreal.LinearColor(1, 1, 0, 0)), mk, 'B'); so = ex('Add'); liga(n0, so, 'A', on); liga(mk, so, 'B'); nz = ex('Normalize'); liga(so, nz, ''); assert ML.connect_material_property(nz, '', MP.MP_NORMAL)
    mr = conta(MARCA, dict(P=P, D=D, Q=Q), 'Riscos'); ri, su, fu = parte(mr, 'r'), parte(mr, 'g'), parte(mr, 'b'); c0, oc = era(MP.MP_BASE_COLOR); r0, orr = era(MP.MP_ROUGHNESS)
    pre = ex('Constant3Vector', constant=unreal.LinearColor(.008, .007, .006, 0))
    if vidro:
        tr = conta(TRINCA, dict(P=P, D=D), 'Trinca'); li, br = parte(tr, 'r'), parte(tr, 'g'); c1 = mist(c0, oc, ex('Constant3Vector', constant=unreal.LinearColor(.75, .8, .82, 0)), li); c2 = mist(c1, '', pre, fu); r1 = mist(r0, orr, num(.75), li)
        o0, oo = era(MP.MP_OPACITY); s1 = ex('Add'); liga(o0, s1, 'A', oo); liga(li, s1, 'B'); s2 = ex('Add'); liga(s1, s2, 'A'); liga(br, s2, 'B'); s3 = ex('Saturate'); liga(s2, s3, ''); ML.connect_material_property(s3, '', MP.MP_OPACITY)
    else:
        c1 = mist(c0, oc, ex('Constant3Vector', constant=unreal.LinearColor(.30, .29, .28, 0)), ri); c2 = mist(c1, '', pre, fu); r1 = mist(r0, orr, num(.62), su); me, om = era(MP.MP_METALLIC); m1 = mist(me, om, num(.75), ri); m2 = mist(m1, '', num(0), fu); ML.connect_material_property(m2, '', MP.MP_METALLIC)
    r2 = mist(r1, '', num(.95), fu); ML.connect_material_property(c2, '', MP.MP_BASE_COLOR); ML.connect_material_property(r2, '', MP.MP_ROUGHNESS)
    e0, oe = era(MP.MP_EMISSIVE_COLOR)
    if e0: e1 = mist(e0, oe, ex('Constant3Vector', constant=unreal.LinearColor(0, 0, 0, 0)), fu); ML.connect_material_property(e1, '', MP.MP_EMISSIVE_COLOR)
    ML.recompile_material(m); E.save_loaded_asset(m, False); s = ML.get_statistics(m); log(novo, 'instrucoes vertice', s.num_vertex_shader_instructions, 'pixel', s.num_pixel_shader_instructions)


try: faz('M_Modelo', 'M_ModeloBatido', False); faz('M_ModeloVidro', 'M_ModeloVidroBatido', True); E.does_asset_exist(B + 'M_ModeloRanger') and faz('M_ModeloRanger', 'M_ModeloRangerBatido', False); log('estrago ok')
except Exception: unreal.log_error('MAPA ' + traceback.format_exc())
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()