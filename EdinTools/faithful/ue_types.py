import unreal as u
for c in [u.MaterialProperty,u.CustomMaterialOutputType,u.CustomOutput,u.MaterialExpressionCustom,u.MaterialExpressionCustomPrimitiveData if hasattr(u,'MaterialExpressionCustomPrimitiveData') else u.MaterialExpressionScalarParameter,u.MaterialShadingModel]:
 u.log_warning('FULL_CLASS '+str([k for k in dir(c) if not k.startswith('_')]))
mat=u.AssetToolsHelpers.get_asset_tools().create_asset('SocketCheck','/Game/Study',u.Material,u.MaterialFactoryNew())
n=u.MaterialEditingLibrary.create_material_expression(mat,u.MaterialExpressionMakeMaterialAttributes,0,0)
u.log_warning('FULL_PINS '+str(u.MaterialEditingLibrary.get_material_expression_input_names(n)))
