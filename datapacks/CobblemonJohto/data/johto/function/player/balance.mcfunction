scoreboard players set @s balance 0
tellraw @s [{"text":"Money: ","color":"gray"},{"text":"₽","color":"green"},{"score":{"name":"@s","objective":"Money"},"color":"green"}]
tellraw @s[scores={Coins=0..}] [{"text":"Coins: ","color":"gray"},{"score":{"name":"@s","objective":"Coins"},"color":"gold"}]
tellraw @s[scores={BattlePoints=0..}] [{"text":"Battle Points: ","color":"gray"},{"score":{"name":"@s","objective":"BattlePoints"},"color":"aqua"}]