# Early Returns

# Not tuned into radio station
execute unless score @s RadioSelect matches 3..8 run return run runmolang "q.run_script('fade_radiostation_music')" @s

# Slots 3-7 - No Radio Card
execute as @s[scores={RadioSelect=3..7},tag=!RadioCard] run return run runmolang "q.run_script('fade_radiostation_music')" @s

# Slot 8 - No EXPN Card
execute as @s[scores={RadioSelect=8},tag=!EXPNCard] run return run runmolang "q.run_script('fade_radiostation_music')" @s

# ----------------------------------------------------------------------
# Slot 5 - Unown Station

# Not in Ruins of Alph
execute as @s[scores={RadioSelect=5}] unless score @s MusicTitles matches 87 unless score @s MusicTitles matches 203 run return run runmolang "q.run_script('fade_radiostation_music')" @s

# In Ruins of Alph
execute as @s[scores={RadioSelect=5}] run return run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/unown')" @s

# ----------------------------------------------------------------------
# Slots 3, 4, 6, 7 - Team Rocket Takeover, Between Dialogue64-Dialogue72
execute as @s[scores={RadioSelect=3..7},tag=Dialogue64,tag=!Dialogue72] run return run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/areas/radiotoweroccupied')" @s

# ----------------------------------------------------------------------
# Slot 3 - Oak and Mary's radio station
execute as @s[scores={RadioSelect=3}] run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/profoakspokemontalk')" @s

# ----------------------------------------------------------------------
# Slot 4 - Lucky Number Show
execute as @s[scores={RadioSelect=4}] run return run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/areas/gamecorner')" @s

# ----------------------------------------------------------------------
# Slot 6 - Buena's Password
execute as @s[scores={RadioSelect=6}] run return run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/buenaspassword')" @s

# ----------------------------------------------------------------------
# Slot 7 - Pokemon Music

# Monday - Pokemon March
execute as @s[scores={RadioSelect=7}] if entity @e[x=-799,y=64,z=-284,dy=3,type=armor_stand,scores={WeekdayTrack=1}] run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/pokemonmarch')" @s

# Tuesday - Pokemon Lullaby
execute as @s[scores={RadioSelect=7}] if entity @e[x=-799,y=64,z=-284,dy=3,type=armor_stand,scores={WeekdayTrack=2}] run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/pokemonlullaby')" @s

# Wednesday Pre-NatDex - Pokemon March
execute as @s[scores={RadioSelect=7,IP=0}] if entity @e[x=-799,y=64,z=-284,dy=3,type=armor_stand,scores={WeekdayTrack=3}] run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/pokemonmarch')" @s

# Wednesday Post-NatDex - Hoenn Sounds
execute as @s[scores={RadioSelect=7,IP=1..}] if entity @e[x=-799,y=64,z=-284,dy=3,type=armor_stand,scores={WeekdayTrack=3}] run runmolang "q.run_script('request_radiostation_music', 'common/radio/route101')" @s

# Thursday Pre-NatDex - Pokemon Lullaby
execute as @s[scores={RadioSelect=7,IP=0}] if entity @e[x=-799,y=64,z=-284,dy=3,type=armor_stand,scores={WeekdayTrack=4}] run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/pokemonlullaby')" @s

# Thursday Post-NatDex - Sinnoh Sounds
execute as @s[scores={RadioSelect=7,IP=1..}] if entity @e[x=-799,y=64,z=-284,dy=3,type=armor_stand,scores={WeekdayTrack=4}] run runmolang "q.run_script('request_radiostation_music', 'common/radio/route201')" @s

# Friday - Pokemon March
execute as @s[scores={RadioSelect=7}] if entity @e[x=-799,y=64,z=-284,dy=3,type=armor_stand,scores={WeekdayTrack=5}] run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/pokemonmarch')" @s

# Saturday - Pokemon Lullaby
execute as @s[scores={RadioSelect=7}] if entity @e[x=-799,y=64,z=-284,dy=3,type=armor_stand,scores={WeekdayTrack=6}] run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/pokemonlullaby')" @s

# Sunday - Pokemon March
execute as @s[scores={RadioSelect=7}] if entity @e[x=-799,y=64,z=-284,dy=3,type=armor_stand,scores={WeekdayTrack=7}] run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/pokemonmarch')" @s

execute as @s[scores={RadioSelect=7}] run return 1

# ----------------------------------------------------------------------
# Slot 8 - Poke Flute
execute as @s[scores={RadioSelect=8}] run return run runmolang "q.run_script('request_radiostation_music', (q.player.has_tag('DSSound') ? 'ds' : 'gb') + '/radio/pokeflute')" @s

# ----------------------------------------------------------------------
