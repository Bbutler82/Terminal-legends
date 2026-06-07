import json
import random
from pathlib import Path

from hero_title import HeroTitle

RACES = ["Human", "Elf", "Dwarf", "Orc", "Halfling"]

WEAPONS = {
    "Knight": ["Longsword", "Battle Axe", "War Hammer"],
    "Wizard": ["Arcane Staff", "Crystal Wand", "Spell Tome"],
    "Rogue": ["Daggers", "Shadow Blade", "Poisoned Knife"],
    "Ranger": ["Longbow", "Twin Blades", "Hunter Spear"]
}

ABILITIES = {
    "Knight": ["Shield Bash", "Iron Guard", "Blade Storm"],
    "Wizard": ["Fireball", "Lightning Bolt", "Arcane Blast"],
    "Rogue": ["Shadow Strike", "Backstab", "Smoke Veil"],
    "Ranger": ["Eagle Shot", "Rapid Arrow", "Beast Call"]
}

WEAKNESSES = ["Fire", "Dark Magic", "Poison", "Ice", "Fear"]

TOWNS = ["Ravenwood", "Ironvale", "Stormkeep", "Silverbrook", "Frost Hollow"]

QUESTS = [
    "Defeat the Shadow Dragon",
    "Recover the Lost Crown",
    "Destroy the Cursed Artifact",
    "Rescue the Lost King",
    "Break the Necromancer's Spell"
]

DATA_FOLDER = Path("data")
SAVE_FOLDER = Path("saves")
SAVE_FILE = SAVE_FOLDER / "last_character.json"
TEXT_SAVE_FILE = SAVE_FOLDER / "last_character.txt"


# ---------- Helper Functions ----------

def load_lines(filename):
    """Load non-empty lines from a text file safely."""
    try:
        with open(filename, "r", encoding="utf-8") as file:
            return [line.strip() for line in file if line.strip()]
    except FileNotFoundError:
        print(f"Error: Could not find {filename}.")
        return []


def fill_template(text, values):
    """Replace each BB placeholder in the template with one value."""
    for value in values:
        text = text.replace("BB", str(value), 1)
    return text


# ---------- Classes ----------

class Character:
    """Parent class for characters that have health and attack power."""

    def __init__(self, name, max_hp, attack):
        self.name = name
        self.max_hp = max_hp
        self.hp = max_hp
        self.attack = attack

    def is_alive(self):
        return self.hp > 0

    def take_damage(self, damage):
        self.hp -= damage
        if self.hp < 0:
            self.hp = 0

    def heal(self, amount):
        self.hp += amount
        if self.hp > self.max_hp:
            self.hp = self.max_hp


class Player(Character):
    """Player character with RPG stats, inventory, title, and combat actions."""

    def __init__(self, name, player_class):
        self.player_class = player_class
        level = random.randint(1, 10)
        max_hp = random.randint(55, 85) + (level * 2)
        attack = random.randint(8, 12) + level

        super().__init__(name, max_hp, attack)

        self.race = random.choice(RACES)
        self.weapon = random.choice(WEAPONS[player_class])
        self.ability = random.choice(ABILITIES[player_class])
        self.weakness = random.choice(WEAKNESSES)
        self.hometown = random.choice(TOWNS)
        self.quest = random.choice(QUESTS)
        self.hero_title = HeroTitle(f"{self.player_class} of {self.hometown}")
        self.level = level
        self.ability_uses = 2
        self.potions = 1
        self.gold = random.randint(10, 40)
        self.enemies_defeated = 0

        self.experience = 0
        self.experience_to_next_level = 30

        self.apply_class_bonus()

    def apply_class_bonus(self):
        """Apply a starting bonus based on the player's class."""
        if self.player_class == "Knight":
            self.max_hp += 15
            self.hp = self.max_hp
        elif self.player_class == "Wizard":
            self.ability_uses = 3
        elif self.player_class == "Rogue":
            self.attack += 2
        elif self.player_class == "Ranger":
            self.gold += 10

    def basic_attack(self, enemy):
        dmg = random.randint(self.attack - 2, self.attack + 2)
        if dmg < 1:
            dmg = 1

        crit_chance = 20
        if self.player_class == "Rogue":
            crit_chance = 35

        if random.randint(1, 100) <= crit_chance:
            dmg *= 2
            print("Critical hit!")

        enemy.take_damage(dmg)
        print("You attack with your", self.weapon, "for", dmg, "damage.")

    def use_ability(self, enemy):
        if self.ability_uses <= 0:
            print("You have no ability uses left.")
            return False

        self.ability_uses -= 1
        dmg = random.randint(self.attack + 3, self.attack + 8)

        if self.player_class == "Wizard":
            dmg += 3

        enemy.take_damage(dmg)
        print("You use", self.ability, "for", dmg, "damage.")
        print("Ability uses left:", self.ability_uses)
        return True

    def use_potion(self):
        if self.potions <= 0:
            print("You do not have any potions.")
            return False

        heal_amount = random.randint(12, 25)
        self.potions -= 1
        self.heal(heal_amount)

        print("You drink a potion and heal", heal_amount, "HP.")
        print("HP:", str(self.hp) + "/" + str(self.max_hp))
        return True

    def run_chance(self):
        if self.player_class == "Rogue":
            return 70
        if self.player_class == "Ranger":
            return 60
        return 50

    def gain_experience(self, amount):
        """Add XP and check for level ups."""
        self.experience += amount

        print("You gained", amount, "XP.")

        while self.experience >= self.experience_to_next_level:
            self.level_up()

    def level_up(self):
        """Increase level and improve stats."""
        self.experience -= self.experience_to_next_level
        self.level += 1
        self.experience_to_next_level += 20

        hp_gain = random.randint(8, 15)
        attack_gain = random.randint(1, 3)

        self.max_hp += hp_gain
        self.hp = self.max_hp
        self.attack += attack_gain
        self.ability_uses += 1

        print("\n************************")
        print("       LEVEL UP!")
        print("************************")
        print("Level:", self.level)
        print("Max HP +", hp_gain)
        print("Attack +", attack_gain)
        print("Ability Uses +1")

    def to_dictionary(self):
        """Convert player data to a dictionary for saving."""
        return {
            "name": self.name,
            "race": self.race,
            "class": self.player_class,
            "title": self.hero_title.title,
            "weapon": self.weapon,
            "ability": self.ability,
            "weakness": self.weakness,
            "hometown": self.hometown,
            "quest": self.quest,
            "level": self.level,
            "hp": self.hp,
            "max_hp": self.max_hp,
            "attack": self.attack,
            "ability_uses": self.ability_uses,
            "gold": self.gold,
            "potions": self.potions,
            "enemies_defeated": self.enemies_defeated,
            "experience": self.experience,
            "experience_to_next_level": self.experience_to_next_level
        }


class Enemy(Character):
    """Enemy character loaded from the enemies.txt file."""

    def __init__(self, name, hp, attack, reward):
        super().__init__(name, hp, attack)
        self.reward = reward

    def attack_player(self, player, defend=False, weakness=False):
        dmg = random.randint(self.attack - 2, self.attack + 2)
        if dmg < 1:
            dmg = 1

        if defend:
            dmg = dmg // 2
            if player.player_class == "Knight":
                dmg -= 1
            if dmg < 1:
                dmg = 1

        if weakness:
            dmg += 2
            print("Your weakness makes the attack hurt more!")

        player.take_damage(dmg)
        print(self.name, "hits you for", dmg, "damage.")


class GameEvent:
    """Random event loaded from events.txt."""

    def __init__(self, name, effect):
        self.name = name
        self.effect = effect

    def activate(self, player):
        print("\n--- Event:", self.name + " ---")

        if self.effect == "heal":
            heal_amount = random.randint(10, 20)
            player.heal(heal_amount)
            print("A warm light surrounds you. You gain", heal_amount, "HP.")

        elif self.effect == "gold":
            gain = random.randint(10, 30)
            player.gold += gain
            print("You find hidden coins and gain", gain, "gold.")

        elif self.effect == "damage":
            dmg = random.randint(8, 18)
            player.take_damage(dmg)
            print("A trap goes off! You lose", dmg, "HP.")

        elif self.effect == "trade":
            print("A merchant offers you a potion for 15 gold.")
            if player.gold >= 15:
                choice = input("Buy it? (y/n): ").lower()
                if choice == "y":
                    player.gold -= 15
                    player.potions += 1
                    print("You bought a potion.")
                else:
                    print("You walk away.")
            else:
                print("You do not have enough gold.")

        elif self.effect == "bonus":
            buff = random.randint(1, 3)
            player.attack += buff
            print("You feel stronger. Attack goes up by", buff)

        print("Status: HP", str(player.hp) + "/" + str(player.max_hp),
              "| Gold", player.gold, "| Potions", player.potions)


class Game:
    """Controls the overall flow of Terminal Legends."""

    def __init__(self):
        self.player = None
        self.enemies = []
        self.events = []

    def build_player(self):
        prompts = load_lines(DATA_FOLDER / "prompts.txt")
        answers = []

        for prompt in prompts:
            answer = input(prompt + " ").strip()
            if answer == "":
                answer = "Unknown"
            answers.append(answer)

        if len(answers) < 2:
            print("Prompt file is missing information. Using default character.")
            name = "Unknown"
            player_class = "Knight"
        else:
            name = answers[0]
            player_class = answers[1].title()

        if player_class not in WEAPONS:
            print("Invalid class. Defaulting to Knight.")
            player_class = "Knight"

        self.player = Player(name, player_class)

    def print_intro(self):
        try:
            with open(DATA_FOLDER / "intro_template.txt", "r", encoding="utf-8") as file:
                intro = file.read()
        except FileNotFoundError:
            intro = "Welcome to Terminal Legends, BB."

        values = [
            self.player.name,
            self.player.race,
            self.player.player_class,
            self.player.weapon,
            self.player.ability,
            self.player.weakness,
            self.player.hometown,
            self.player.quest
        ]

        intro = fill_template(intro, values)
        print()
        print(intro)
        print()

    def print_character(self):
        player = self.player
        print("=================================")
        print("        CHARACTER SHEET")
        print("=================================")
        print("Name:", player.name)
        print("Race:", player.race)
        print("Class:", player.player_class)
        print("Title:", player.hero_title.title)
        print("Weapon:", player.weapon)
        print("Ability:", player.ability)
        print("Weakness:", player.weakness)
        print("Hometown:", player.hometown)
        print("Quest:", player.quest)
        print("Level:", player.level)
        print("XP:", str(player.experience) + "/" + str(player.experience_to_next_level))
        print("HP:", str(player.hp) + "/" + str(player.max_hp))
        print("Attack:", player.attack)
        print("Gold:", player.gold)
        print("Potions:", player.potions)
        print("Ability Uses:", player.ability_uses)
        print()

    def save_character(self):
        SAVE_FOLDER.mkdir(exist_ok=True)
        player_data = self.player.to_dictionary()

        with open(SAVE_FILE, "w", encoding="utf-8") as file:
            json.dump(player_data, file, indent=4)

        with open(TEXT_SAVE_FILE, "w", encoding="utf-8") as file:
            file.write("TERMINAL LEGENDS - LAST CHARACTER\n")
            file.write("---------------------------------\n")
            for key, value in player_data.items():
                file.write(f"{key.title().replace('_', ' ')}: {value}\n")

    def load_character(self):
        """Load the last saved character from JSON."""
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)
        except FileNotFoundError:
            print("No saved character found.")
            return False

        self.player = Player(data["name"], data["class"])

        self.player.race = data["race"]
        self.player.weapon = data["weapon"]
        self.player.ability = data["ability"]
        self.player.weakness = data["weakness"]
        self.player.hometown = data["hometown"]
        self.player.quest = data["quest"]
        self.player.hero_title.title = data["title"]
        self.player.level = data["level"]
        self.player.hp = data["hp"]
        self.player.max_hp = data["max_hp"]
        self.player.attack = data["attack"]
        self.player.ability_uses = data["ability_uses"]
        self.player.gold = data["gold"]
        self.player.potions = data["potions"]
        self.player.enemies_defeated = data["enemies_defeated"]

        self.player.experience = data.get("experience", 0)
        self.player.experience_to_next_level = data.get("experience_to_next_level", 30)

        print("\nLoaded saved character:", self.player.name)
        return True

    def load_enemies(self):
        lines = load_lines(DATA_FOLDER / "enemies.txt")
        enemies = []

        for line in lines:
            parts = line.split(",")
            try:
                if len(parts) == 4:
                    name = parts[0].strip()
                    hp = int(parts[1].strip())
                    attack = int(parts[2].strip())
                    reward = parts[3].strip().lower()
                    enemies.append(Enemy(name, hp, attack, reward))
            except ValueError:
                print("Skipping invalid enemy line:", line)

        self.enemies = enemies

    def load_events(self):
        lines = load_lines(DATA_FOLDER / "events.txt")
        events = []

        for line in lines:
            parts = line.split(",")
            if len(parts) == 2:
                name = parts[0].strip()
                effect = parts[1].strip().lower()
                events.append(GameEvent(name, effect))

        self.events = events

    def weakness_match(self, enemy_name):
        weakness = self.player.weakness.lower()
        enemy_name = enemy_name.lower()

        if weakness in enemy_name:
            return True
        if weakness == "fire" and ("dragon" in enemy_name or "drake" in enemy_name):
            return True
        if weakness == "dark magic" and ("shadow" in enemy_name or "skeleton" in enemy_name):
            return True
        if weakness == "poison" and ("rogue" in enemy_name or "venom" in enemy_name):
            return True
        if weakness == "ice" and "frost" in enemy_name:
            return True
        if weakness == "fear" and ("ogre" in enemy_name or "dragon" in enemy_name):
            return True

        return False

    def choice_scene(self):
        scene = random.randint(1, 4)

        if scene == 1:
            self.fork_in_road_scene()
        elif scene == 2:
            self.abandoned_wagon_scene()
        elif scene == 3:
            self.ancient_shrine_scene()
        else:
            self.broken_bridge_scene()

    def get_choice(self, valid_choices):
        """Keep asking until the player enters a valid choice."""
        choice = ""

        while choice not in valid_choices:
            choice = input("Choose: ").strip()

            if choice not in valid_choices:
                print("Invalid choice.")

        return choice

    def fork_in_road_scene(self):
        player = self.player

        print("\nYou reach a fork in the road.")
        print("A ruined tower stands to the east, while a dark forest waits to the west.")
        print("1. Search the ruined tower")
        print("2. Enter the dark forest")
        print("3. Rest by the roadside")

        choice = self.get_choice(["1", "2", "3"])

        if choice == "1":
            print("\nYou search the ruined tower and find hidden treasure.")
            gold_found = random.randint(15, 35)
            player.gold += gold_found
            print("You gain", gold_found, "gold.")

        elif choice == "2":
            print("\nYou enter the dark forest and something attacks!")
            self.start_random_combat()

        else:
            print("\nYou rest by the roadside.")
            heal_amount = random.randint(10, 20)
            player.heal(heal_amount)
            print("You recover", heal_amount, "HP.")

    def abandoned_wagon_scene(self):
        player = self.player

        print("\nYou find an abandoned wagon beside the road.")
        print("Its wheels are broken, but supplies may still be inside.")
        print("1. Search the wagon")
        print("2. Check for survivors")
        print("3. Leave it alone")

        choice = self.get_choice(["1", "2", "3"])

        if choice == "1":
            print("\nYou search the wagon and find useful supplies.")
            player.potions += 1
            gold_found = random.randint(5, 20)
            player.gold += gold_found
            print("You gain 1 potion and", gold_found, "gold.")

        elif choice == "2":
            print("\nA hidden bandit leaps from behind the wagon!")
            self.start_random_combat()

        else:
            print("\nYou decide not to risk it and continue onward.")

    def ancient_shrine_scene(self):
        player = self.player

        print("\nYou discover an ancient shrine glowing with blue light.")
        print("The air feels heavy with magic.")
        print("1. Pray at the shrine")
        print("2. Touch the glowing stone")
        print("3. Walk away")

        choice = self.get_choice(["1", "2", "3"])

        if choice == "1":
            print("\nA warm light surrounds you.")
            heal_amount = random.randint(15, 30)
            player.heal(heal_amount)
            print("You recover", heal_amount, "HP.")

        elif choice == "2":
            print("\nPower rushes through your weapon.")
            attack_gain = random.randint(1, 3)
            player.attack += attack_gain
            print("Attack increases by", attack_gain)

        else:
            print("\nYou leave the shrine untouched.")

    def broken_bridge_scene(self):
        player = self.player

        print("\nA broken bridge blocks your path across a deep ravine.")
        print("Rotten boards creak in the wind.")
        print("1. Cross carefully")
        print("2. Search for another path")
        print("3. Repair the bridge")

        choice = self.get_choice(["1", "2", "3"])

        if choice == "1":
            if random.randint(1, 100) <= 50:
                print("\nYou cross safely and find coins on the other side.")
                gold_found = random.randint(10, 30)
                player.gold += gold_found
                print("You gain", gold_found, "gold.")
            else:
                print("\nA board snaps beneath your feet!")
                damage = random.randint(8, 18)
                player.take_damage(damage)
                print("You take", damage, "damage.")

        elif choice == "2":
            print("\nThe longer path is safer, but tiring.")
            heal_amount = random.randint(5, 12)
            player.heal(heal_amount)
            print("You catch your breath and recover", heal_amount, "HP.")

        else:
            print("\nYou repair the bridge and feel proud of your work.")
            xp_gain = random.randint(8, 15)
            player.gain_experience(xp_gain)

    def start_random_combat(self):
        """Start combat with a random enemy."""
        if len(self.enemies) > 0:
            enemy = random.choice(self.enemies)

            enemy_copy = Enemy(
                enemy.name,
                enemy.max_hp,
                enemy.attack,
                enemy.reward
            )

            self.combat(enemy_copy)
        else:
            print("No enemies are nearby.")


    def combat(self, enemy):
        player = self.player
        print("\nA", enemy.name, "appears!")
        print(enemy.name, "has", enemy.hp, "HP.")

        weak = self.weakness_match(enemy.name)
        if weak:
            print("This enemy connects with your weakness:", player.weakness)

        while enemy.is_alive() and player.is_alive():
            print("\nYour HP:", str(player.hp) + "/" + str(player.max_hp), "| Enemy HP:", enemy.hp)
            print("1. Attack")
            print("2. Defend")
            print("3. Use Ability")
            print("4. Run")
            print("5. Use Potion")
            choice = self.get_choice(["1", "2", "3", "4", "5"])

            defend = False

            if choice == "1":
                player.basic_attack(enemy)

            elif choice == "2":
                defend = True
                print("You brace yourself for the next attack.")

            elif choice == "3":
                used_ability = player.use_ability(enemy)
                if not used_ability:
                    continue

            elif choice == "4":
                if random.randint(1, 100) <= player.run_chance():
                    print("You escape safely!")
                    return
                else:
                    print("You fail to escape!")



            elif choice == "5":

                player.use_potion()


            else:

                if choice != "":
                    print("Invalid choice.")

                continue

            if enemy.is_alive():
                enemy.attack_player(player, defend, weak)

        if not player.is_alive():
            print("You have been defeated...")
            return

        print("You defeated", enemy.name + "!")

        player.enemies_defeated += 1

        xp_gain = random.randint(10, 25)
        player.gain_experience(xp_gain)

        self.give_reward(enemy)

    def give_reward(self, enemy):
        player = self.player

        if enemy.reward == "coins":
            gain = random.randint(8, 25)
            player.gold += gain
            print("You gain", gain, "gold.")

        elif enemy.reward == "potion":
            player.potions += 1
            print("You found a potion.")

        elif enemy.reward == "boss":
            xp_gain = random.randint(50, 75)
            player.gain_experience(xp_gain)

            gain = random.randint(75, 125)
            player.gold += gain
            print("You claim the dragon's hoard worth", gain, "gold.")

        elif enemy.reward == "treasure":
            gain = random.randint(30, 75)
            player.gold += gain
            print("You found treasure worth", gain, "gold.")

    def boss_fight(self):
        boss = Enemy("Shadow Dragon", 55, 18, "boss")
        print("\n================================")
        print("           FINAL BOSS")
        print("================================")
        print("The ground shakes as the Shadow Dragon rises before you!")
        self.combat(boss)

    def print_status(self):
        player = self.player
        print("\nCurrent Status -> HP:", str(player.hp) + "/" + str(player.max_hp),
              "| Gold:", player.gold,
              "| Potions:", player.potions,
              "| Ability Uses:", player.ability_uses,
              "| XP:", str(player.experience) + "/" + str(player.experience_to_next_level))
        print()

    def print_ending(self):
        player = self.player

        print("\n================================")
        print("             ENDING")
        print("================================")

        if not player.is_alive():
            player.hero_title.title = "Fallen Legend"
            print("Ending: FALLEN LEGEND")
            print("Final Title:", player.hero_title.title)
            print("The shadows claim your final breath, but your courage becomes legend.")
            print("Though your quest ends here, your name will not be forgotten.")

        elif player.enemies_defeated >= 2 and player.gold >= 100:
            player.hero_title.title = "Dragon Slayer"
            print("Ending: TRUE LEGEND")
            print("Final Title:", player.hero_title.title)
            print("You defeat the Shadow Dragon and bring peace back to the kingdom.")
            print(player.name, "returns to", player.hometown, "as one of the greatest heroes in history.")

        elif player.enemies_defeated >= 3:
            player.hero_title.title = "Kingdom Hero"
            print("Ending: KINGDOM HERO")
            print("Final Title:", player.hero_title.title)
            print("You complete your quest and return home victorious.")
            print("Songs are sung about your journey across the land.")

        elif player.enemies_defeated >= 2:
            player.hero_title.title = "Battle-Worn Survivor"
            print("Ending: BATTLE-WORN SURVIVOR")
            print("Final Title:", player.hero_title.title)
            print("You survive the darkness and live to tell the tale.")

        else:
            player.hero_title.title = "Quiet Victor"
            print("Ending: QUIET VICTORY")
            print("Final Title:", player.hero_title.title)
            print("You survive the adventure and your journey continues.")

    def run(self):
        print("=================================")
        print("        TERMINAL LEGENDS")
        print("=================================")
        print("1. New Game")
        print("2. Load Last Character")

        choice = input("Choose: ")

        if choice == "2":
            loaded = self.load_character()

            if not loaded:
                print("Starting a new game instead.")
                self.build_player()
                self.save_character()
        else:
            self.build_player()
            self.save_character()

        self.print_intro()
        self.print_character()

        print("(Saved character to: saves/last_character.json)")
        print("(Readable copy saved to: saves/last_character.txt)\n")
        print("Your journey begins beneath a darkened sky.")
        print("Rumors of danger echo across the land.\n")

        self.load_enemies()
        self.load_events()

        if len(self.enemies) == 0:
            print("No enemies were loaded. The game cannot continue.")
            return

        for scene in range(1, 7):
            if not self.player.is_alive():
                break

            print("========== Scene", str(scene) + "/6 ==========")
            input("Press Enter to continue...")

            scene_type = random.randint(1, 2)

            if scene_type == 1:
                self.choice_scene()

            else:
                enemy = random.choice(self.enemies)

                enemy_copy = Enemy(
                    enemy.name,
                    enemy.max_hp,
                    enemy.attack,
                    enemy.reward
                )

                self.combat(enemy_copy)

            # Chance for a random event after the scene
            if self.player.is_alive() and len(self.events) > 0:
                if random.randint(1, 100) <= 35:
                    print("\n--- Travel Event ---")
                    event = random.choice(self.events)
                    event.activate(self.player)

            if not self.player.is_alive():
                break

            if self.player.potions > 0 and self.player.hp < self.player.max_hp:
                choice = input("Use a potion before moving on? (y/n): ").lower()

                if choice == "y":
                    self.player.use_potion()

            self.print_status()

        if self.player.is_alive():
            self.boss_fight()

        self.print_ending()
        self.save_character()



def run_game():
    game = Game()
    game.run()

