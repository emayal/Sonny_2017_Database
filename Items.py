"""
emayal - 2025-10-21
Converts the decompiled item list to a CSV file
"""

"""
Constants
"""
INPUT_FILE = 'ItemPool.cs'
OUTPUT_FILE = 'Items.csv'
ATTRIBUTES = ['ID', 'Name', 'Icon name', 'Rarity', 'Type', 'Level', 'Power mod', 'Defense mod', 'Speed mod', 'Vitality mod', 'Hit. bonus', 'Crit. bonus', 'Element power', 'Element defense', 'Mechanic ID']
LONGEST_ATTRIBUTE = 17 # "Lightning Defense"

"""
Exception for a line this program cannot read
"""
class UnknownLineError(Exception):
    pass

"""
Class representing items in Sonny (2017)
"""
class Item:

    """
    Create an Item instance.
    id, name, icon_filename, rarity and item_type is required.
    level, power_mod, defense_mod, speed_mod, vitality_mod, hit_bonus, crit_bonus and mechanic_id is not required. The default value represents an unset stat.
    """
    def __init__(self,
                 id             : str,
                 name           : str,
                 icon_name      : str,
                 rarity         : str,
                 item_type      : str, # type is reserved in python :(
                 level          : int   =  0, # -1 means no level set
                 power_mod      : float =  0.0,
                 defense_mod    : float =  0.0,
                 speed_mod      : float =  0.0,
                 vitality_mod   : float =  0.0,
                 hit_bonus      : float =  0.0,
                 crit_bonus     : float =  0.0,
                 element_power  : dict  = {},
                 element_defense: dict  = {},
                 mechanic_id    : int   = -1): # -1 means no mechanic added
        self.id              = id
        self.name            = name
        self.icon_name       = icon_name
        self.rarity          = rarity
        self.item_type       = item_type
        self.level           = level
        self.power_mod       = power_mod
        self.defense_mod     = defense_mod
        self.speed_mod       = speed_mod
        self.vitality_mod    = vitality_mod
        self.hit_bonus       = hit_bonus
        self.crit_bonus      = crit_bonus
        self.element_power   = element_power
        self.element_defense = element_defense
        self.mechanic_id     = mechanic_id

    """
    Returns a string containing some of the item's stats
    """
    def __str__(self) -> str:
        result = f'{self.name}\n'
        if self.level > 0:
            result += f'Level {self.level}\n'
        else:
            result += 'Level not set\n'
        result += f'{self.rarity} {self.item_type}\n'
        result += '-'*18 + '\n'

        if self.power_mod > 0:
            result += f'Power Mod'.ljust(LONGEST_ATTRIBUTE) + f': {self.power_mod}\n' # Longest attribute is "Lightning Defense" (17)
        if self.defense_mod > 0:
            result += f'Defense Mod'.ljust(LONGEST_ATTRIBUTE) + f': {self.defense_mod}\n'
        if self.speed_mod > 0:
            result += f'Speed Mod'.ljust(LONGEST_ATTRIBUTE) + f': {self.speed_mod}\n'
        if self.vitality_mod > 0:
            result += f'Vitality Mod'.ljust(LONGEST_ATTRIBUTE) + f': {self.vitality_mod}\n'
        if self.hit_bonus > 0:
            result += f'Hit. Bonus'.ljust(LONGEST_ATTRIBUTE) + f': {self.hit_bonus}\n'
        if self.crit_bonus > 0:
            result += f'Crit. Bonus'.ljust(LONGEST_ATTRIBUTE) + f': {self.crit_bonus}\n'
        if len(self.element_power) > 0:
            for element in self.element_power:
                result += f'{element} Power'.ljust(LONGEST_ATTRIBUTE) + f': {self.element_power[element]}\n'
        if len(self.element_defense) > 0:
            for element in self.element_defense:
                result += f'{element} Defense'.ljust(LONGEST_ATTRIBUTE) + f': {self.element_defense[element]}\n'
        if self.mechanic_id >= 0:
            result += f'Mechanic'.ljust(LONGEST_ATTRIBUTE) + f': {self.mechanic_id}\n'
        return result
    
    """
    Returns a representation of an Item instance
    """
    def __repr__(self) -> str:
        result = 'Item('
        result += f'id = {self.id}, '
        result += f'name = {self.name}, '
        result += f'icon_name = {self.icon_name}, '
        result += f'rarity = {self.rarity}, '
        result += f'item_type = {self.item_type}, '
        result += f'level = {self.level}, '
        result += f'power_mod = {self.power_mod}, '
        result += f'defense_mod = {self.defense_mod}, '
        result += f'speed_mod = {self.speed_mod}, '
        result += f'vitality_mod = {self.vitality_mod}, '
        result += f'hit_bonus = {self.hit_bonus}, '
        result += f'crit_bonus = {self.crit_bonus}, '
        result += f'element_power = {self.element_power}, '
        result += f'element_defense = {self.element_defense}, '
        result += f'mechanic_id = {self.mechanic_id})'
        return result

    """
    Compares two Item instances using their level, return True if self's level is lower than other's level
    """
    def __lt__(self, other) -> bool:
        return self.level < other.level

    """
    Compares two Item instances using their level, return True if they are equal
    """
    def __eq__(self, other) -> bool:
        return self.level == other.level
    
    """
    Returns the Item instance attributs in csv_format
    """
    def csv_format(self, separator: str = ',') -> str:
        result = f'{self.id}' + separator
        result += f'{self.name}' + separator
        result += f'{self.icon_name}' + separator
        result += f'{self.rarity}' + separator
        result += f'{self.item_type}' + separator
        result += f'{self.level}' + separator
        result += f'{self.power_mod}' + separator
        result += f'{self.defense_mod}' + separator
        result += f'{self.speed_mod}' + separator
        result += f'{self.vitality_mod}' + separator
        result += f'{self.hit_bonus}' + separator
        result += f'{self.crit_bonus}' + separator
        result += f'"{self.element_power}"' + separator # elemet_power and element_defense are dictionaries
        result += f'"{self.element_defense}"' + separator
        result += f'{self.mechanic_id}'
        return result


"""
Reads items from a file with the given filename, and returns a list of Item instances
"""
def read_items(filename: str) -> list:
    with open(filename, 'r', encoding='utf-8') as file:
        
        # Skip ahead to the item list
        line = ''
        while line != 'int maxLevel9 = KJSingleton<ZonePool>.Singleton.zoneList[8].MaxLevel;': # Immediately before the item list
            line = file.readline().strip()
            
        # Iterate through the item list
        items = []
        line = file.readline().strip()
        while line != '}': # Immediately after the item list
            id = name = icon_name = rarity = item_type = ''
            level = 0 
            power_mod = defense_mod = speed_mod = vitality_mod = hit_bonus = crit_bonus = 0.0
            mechanic_id = -1
            element_power = {} 
            element_defense = {} # cannot have both on the same line, dicts are objects
            name, id = line.removeprefix('this.Create("').removesuffix('");').split('", "')
            
            line = file.readline().strip()

            # Iterate through an item's stats
            while 'this.Create(' not in line and '}' not in line:
                if 'icon' in line:
                    icon_name = line.removeprefix('this.item.icon = "').removesuffix('";')
                elif 'itemType' in line:
                    item_type = line.removeprefix('this.item.itemType = ItemType.').removesuffix(';')
                elif 'rarity' in line:
                    rarity = line.removeprefix('this.item.rarity = ItemRarity.').removesuffix(';')
                elif 'level' in line:
                    level = int(line.removeprefix('this.item.level = ').removesuffix(';'))
                elif 'powerX' in line:
                    power_mod = float(line.removeprefix('this.item.powerX = ').removesuffix('f;'))
                elif 'defenseX' in line:
                    defense_mod = float(line.removeprefix('this.item.defenseX = ').removesuffix('f;'))
                elif 'speedX' in line:
                    speed_mod = float(line.removeprefix('this.item.speedX = ').removesuffix('f;'))
                elif 'vitalityX' in line:
                    vitality_mod = float(line.removeprefix('this.item.vitalityX = ').removesuffix('f;'))
                elif 'hitFlat' in line:
                    hit_bonus = float(line.removeprefix('this.item.hitFlat = ').removesuffix('f;'))
                elif 'critFlat' in line:
                    crit_bonus = float(line.removeprefix('this.item.critFlat = ').removesuffix('f;'))
                elif '].power' in line: # Element power
                    element, element_mod = line.removeprefix('this.item.elementDict[Element.').removesuffix('f;').split('].power = ')
                    element_power[element] = float(element_mod)
                elif '].defense' in line: # Element defense
                    element, element_mod = line.removeprefix('this.item.elementDict[Element.').removesuffix('f;').split('].defense = ')
                    element_defense[element] = float(element_mod)
                elif 'mechanicId' in line:
                    mechanic_id = int(line.removeprefix('this.item.mechanicId = ').removesuffix(';'))
                else:
                    raise UnknownLineError(f'This line cannot be read: {line}')
                line = file.readline().strip()
            items.append(Item(id, name, icon_name, rarity, item_type, level, power_mod, defense_mod, speed_mod, vitality_mod, hit_bonus, crit_bonus, element_power, element_defense, mechanic_id))
    return items

def write_items(filename: str, header: list, items: list):
    with open(filename, 'w', encoding='utf-8') as file:
        file.write(list_to_csv(header) + '\n')
        for item in items:
            file.write(item.csv_format() + '\n')

def print_list(items: list):
    for index, item in enumerate(items):
        print(item)

def list_to_csv(input_list: list, separator: str = ',') -> str:
    result = ''
    for element in input_list:
        result += str(element) + separator
    return result[:-1]
    

def main():
    items = read_items(INPUT_FILE)
    print_list(items)
    print(f'Total item count: {len(items)}')
    write_items(OUTPUT_FILE, ATTRIBUTES, items)

if __name__ == "__main__":
    main()