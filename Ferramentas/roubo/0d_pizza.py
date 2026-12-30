# -*- coding: utf-8 -*-
"""ROUBO 0d (rodar.ps1 roubo/0d_pizza.py -Editor): SM_pizza (32 cm) e as cores dela, em /Game/Roubo/Modelos."""
import math, os, sys, unreal
F = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, os.path.join(F, 'mapa')); import malha
E = unreal.EditorAssetLibrary; ml = unreal.MaterialEditingLibrary; P = '/Game/Roubo/Modelos/'; ma = {}
for n, c in dict(massa=(.62, .33, .10), queijo=(.88, .52, .09), molho=(.45, .035, .015), folha=(.05, .22, .035)).items():
    k = 'M_pizza_' + n; m = E.load_asset(P + k) if E.does_asset_exist(P + k) else unreal.AssetToolsHelpers.get_asset_tools().create_asset(k, P[:-1], unreal.Material, unreal.MaterialFactoryNew()); ml.delete_all_material_expressions(m)
    x = ml.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -400, 0); x.set_editor_property('constant', unreal.LinearColor(*c, 1)); ml.connect_material_property(x, '', unreal.MaterialProperty.MP_BASE_COLOR)
    y = ml.create_material_expression(m, unreal.MaterialExpressionConstant, -400, 200); y.set_editor_property('r', .55); ml.connect_material_property(y, '', unreal.MaterialProperty.MP_ROUGHNESS); ml.recompile_material(m); E.save_loaded_asset(m, False); ma[n] = m
M = malha.Malha(); M.cilindro(0, 0, 0, .15, .012, 'massa', 32, .16, fundo=True); M.cilindro(0, 0, .012, .16, .010, 'massa', 32, .142, tampa=False)
M.cilindro(0, 0, .012, .143, .005, 'molho', 32); M.cilindro(0, 0, .017, .134, .003, 'queijo', 32)
for g, r in [(k * 1.047 + .5, .085) for k in range(6)] + [(0, 0)]: M.cilindro(math.cos(g) * r, math.sin(g) * r, .020, .025, .003, 'molho', 16, .023)
for k in range(6): M.caixa(math.cos(k * 1.047) * .053, math.sin(k * 1.047) * .053, .020, .028, .012, .002, 'folha', k * 2.1)
x = malha.salvar(M, P + 'SM_pizza', lambda n: ma[n], nanite=False, colisao=False); unreal.log('MAPA pizza ok %s' % x.get_bounding_box())
import os
if os.environ.get('MAPA_SAIR') == '1': unreal.SystemLibrary.quit_editor()
