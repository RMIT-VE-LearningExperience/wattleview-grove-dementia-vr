cd /path/to/CharacterDesign; ./ue.sh "import studio
a=studio.find_actor('David_R2'); 
for c in a.get_components_by_class(unreal.SkeletalMeshComponent): print(c.get_name(), c.get_position(), c.get_play_rate() if hasattr(c,'get_play_rate') else '', c.get_editor_property('animation_data').anim_to_play if c.get_name()=='Body' else '', c.get_socket_location('foot_l'), c.get_socket_location('foot_r'))"
