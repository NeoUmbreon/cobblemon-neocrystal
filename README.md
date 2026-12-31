# Cobblemon NeoCrystal
![Minecraft](https://img.shields.io/badge/Minecraft-1.21.1-green)
![Cobblemon](https://img.shields.io/badge/Cobblemon-Modrinth-red?logo=modrinth)

> WIP. Report any bugs you encounter!

This is an overhaul of Jond's [Cobblemon Johto](https://www.curseforge.com/minecraft/worlds/cobblemon-johto) adventure map.

![image](.github/images/ssaqua.jpg)


## Features

### Audio
- Includes both Game Boy and DS sound modes, in one resource pack
    - Sound mode is per-player and can be toggled at any time
- Game Boy music is edited to loop seamlessly[^seamlessness-disclaimer] instead of fading out
- Higher-quality audio files
- Global sound events
    - Hear other players enter/exit buildings, use escape ropes, cut trees, etc
- Added new/missing sound events & music tracks

### Battle
- Trainers can spot you for battle from a distance!
- Double battles for applicable trainers
- A proper rematch system with the VS Seeker
- Trainer battles prevent you from running away

### Challenge Mode
- Level curve has been adjusted to reach level 100
- Harder trainer battles
    - All trainers have custom teams
    - Gym Leaders and important trainers have custom movesets, held items, and stats
- Game progression changes
    - Progression of first 3 Gyms is Azalea -> Goldenrod -> Violet
- Completely optional, and [enforced by the server](#server-enforced-map-specific-settings-eg-challenge-mode)
- Heavily inspired by [Lunatic Crystal](https://www.pokecommunity.com/threads/pokemon-lunatic-crystal-v1-7.525483/)

### Other Features & Changes
- Enhanced Safari Zone
    - Multiplayer!
    - Faster generation & teardown
- Reworked Battle Tower
    - Multiplayer!!
    - Multiple battle formats: singles, doubles, triples, multi with NPC or player partners
    - Multiple available battle rooms
    - More accurate mechanics to Gen 4
- Updated Trainer skins, courtesy of [Skycrafts](https://www.planetminecraft.com/member/skycrafts/)
- More accurate Trainer dialogue
- Improved in-game trade NPCs
- Updated shopkeepers with improved dialogue flow and updated stock
- More accurate spawn data
- Move tutors
- Re-implemented missing quests/events from HGSS
- Whiteout deducts money and is enabled by default
- Detection-based Surfing music
- Bicycle music no longer overwrites all other music
- Reworked Game Corner slot machines
- Particles are displayed above uncollected item pickups

### Fixes
- Many minor bugfixes, optimizations, and consistency improvements
    - Like a lot, too many to list
        - We promise


## Prerequisites

### Mods
> [!IMPORTANT]
> Created for Fabric 1.21.1. NeoForge is untested.  
> Install each mod's required dependencies as well.  

**Required**
- [Cobblemon](https://modrinth.com/mod/cobblemon/versions?g=1.21.1)
- [Cobblemon Trainer Battle Commands](https://modrinth.com/mod/tbcs/versions?g=1.21.1)

**Recommended**
- [AllTheMons](https://modrinth.com/datapack/allthemons/versions?g=1.21.1)
    - Adds many models that are missing from Cobblemon, and improves upon many more.
    - For the simplest install and compatibility reasons[^atm-note], we recommend the mod ***instead*** of the datapack
- [Fix Cobblemon Pokemon Experience](https://modrinth.com/mod/fix-cobblemon-pokemon-experience/versions?g=1.21.1)
    - Applies experience gain at defeat instead of end-of-battle.
- A Backpack or TM case mod of your choice
    - Without one, you will struggle with inventory space.

### World
> [!IMPORTANT]
> Use a fresh install of the map for the best experience.  

1. Download the map from [CurseForge](https://www.curseforge.com/minecraft/worlds/cobblemon-johto/files/7507302).
2. From the downloaded `.zip` file:
    - Copy/move the `Johto` folder into your `minecraft/saves` folder. **Do not rename it.**


## Installation

### Files
1. Download `johto-cobblemon.zip` from the [Releases](../../releases) page.
2. From the downloaded `.zip` file:
    - Copy/move the `config` folder into your `minecraft` folder.
    - Copy/move the `Johto` folder into your `minecraft/saves` folder, overwriting files when asked.

**You're done. Enjoy!**


## Optional Configuration

#### Music Pack
> [!NOTE]
> This *replaces* the original "Cobblemon Johto Music Pack".  
> The original is not required, and will not function with this datapack loaded.  

1. Download `CobblemonJohtoMusicPack.zip` from [here](https://www.github.com/spacky1/cobblemon-johto-music-pack/releases/tag/nightly).
2. Copy/move the `.zip` file into your `resourcepacks` folder.
3. In Minecraft, enable the resource pack named `CobblemonJohtoMusicPack`.

#### Server-enforced map-specific settings (e.g. challenge mode)
- Run this command: `/opendialogue serverconfig @s`

#### Running this on a dedicated server?
- Ensure these values are set in your `server.properties`
```properties
enable-command-block=true
difficulty=peaceful
gamemode=adventure
level-name=Johto
resource-pack=https://github.com/NeoUmbreon/johto-cobblemon/releases/download/nightly/CobblemonJohtoResourcePack.zip
```
- Clients will need to install the optional Music Pack themselves.


## Credits & Thanks
- [Jond](https://www.curseforge.com/members/jondgames/projects) for the original map & datapack
- [Skycrafts](https://www.planetminecraft.com/member/skycrafts/) for providing the trainer skins

![image](.github/images/ludicolo.jpg)

> Ludicolo not included. Use only as directed. Contains small parts - not suitable for children under 1 year of age. Subject to change without notice. User assumes full responsibility. Do not drive or operate machinery while playing. If rash, irritation, redness, or swelling occurs, discontinue usage. Warranty void if seal is broken. Pokémon only available while supplies last.

[^seamlessness-disclaimer]: Seamlessness not guaranteed; Minecraft audio via commands is finicky :(
[^atm-note]: AllTheMons adds spawns that are incompatible with ours.  
We disable all spawns other than ours, but for this to work, they must be loaded BEFORE our datapack. Using the mod version of ATM resolves this automatically.  
If you want to use the datapack instead of the mod, you must either:  
a) ensure the ATM datapack is loaded before ours  
b) delete the `data/special_spawn` and `data/cobblemon/spawn_pool_world` folders from ATM
