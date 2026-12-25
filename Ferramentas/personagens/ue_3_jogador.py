# -*- coding: utf-8 -*-
"""PERSONAGENS 3 (dentro da Unreal, commandlet serve): veste o jogador com um personagem Rocketbox.
Para trocar de personagem mude QUEM (qualquer SKM_* masculino de /Game/Pessoas/Modelos)."""
import unreal
QUEM = 'Male_Adult_18'
E = unreal.EditorAssetLibrary
unreal.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(['/Game'], True)
b = E.load_asset('/Game/ThirdPerson/Blueprints/BP_ThirdPersonCharacter')
m = unreal.get_default_object(b.generated_class()).mesh
print_ = lambda *a: unreal.log('MAPA ' + ' '.join(map(str, a)))
print_('antes', m.get_skeletal_mesh_asset().get_name(), m.get_editor_property('relative_location'), m.get_editor_property('relative_rotation'))
m.set_skeletal_mesh_asset(E.load_asset('/Game/Pessoas/Modelos/SKM_' + QUEM))
m.set_editor_property('override_materials', [])
m.set_editor_property('animation_mode', unreal.AnimationMode.ANIMATION_BLUEPRINT)
m.set_editor_property('anim_class', E.load_blueprint_class('/Game/Pessoas/Jogador/ABP_Unarmed_RB'))
m.set_editor_property('relative_location', unreal.Vector(0, 0, -95))
unreal.BlueprintEditorLibrary.compile_blueprint(b)
E.save_loaded_asset(b, False)
m = unreal.get_default_object(b.generated_class()).mesh
print_('agora', m.get_skeletal_mesh_asset().get_name(), m.get_editor_property('anim_class').get_name(), [x.get_name() for x in m.get_materials()])
