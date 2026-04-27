"""
Soulforge - Upgrade System
Mid-run (temporary) and Meta (permanent) upgrades
"""

import random
from utils import *

# Mid-run upgrade pool
MID_RUN_UPGRADES = [
    {
        "id": "attack_speed_1",
        "name": "Swift Strikes",
        "description": "+20% Attack Speed",
        "rarity": "common",
        "icon": "⚔",
        "type": "attack_speed",
        "value": 0.2
    },
    {
        "id": "attack_speed_2",
        "name": "Blade Mastery",
        "description": "+35% Attack Speed",
        "rarity": "rare",
        "icon": "⚔",
        "type": "attack_speed",
        "value": 0.35
    },
    {
        "id": "damage_1",
        "name": "Power Boost",
        "description": "+25% Damage",
        "rarity": "common",
        "icon": "💪",
        "type": "damage",
        "value": 0.25
    },
    {
        "id": "damage_2",
        "name": "Devastating Blows",
        "description": "+50% Damage",
        "rarity": "rare",
        "icon": "💪",
        "type": "damage",
        "value": 0.5
    },
    {
        "id": "damage_3",
        "name": "Soul Crusher",
        "description": "+75% Damage",
        "rarity": "epic",
        "icon": "💪",
        "type": "damage",
        "value": 0.75
    },
    {
        "id": "speed_1",
        "name": "Quick Feet",
        "description": "+15% Movement Speed",
        "rarity": "common",
        "icon": "👟",
        "type": "speed",
        "value": 0.15
    },
    {
        "id": "speed_2",
        "name": "Wind Walker",
        "description": "+30% Movement Speed",
        "rarity": "rare",
        "icon": "👟",
        "type": "speed",
        "value": 0.3
    },
    {
        "id": "projectile_1",
        "name": "Multi-Strike",
        "description": "+1 Projectile",
        "rarity": "rare",
        "icon": "➴",
        "type": "projectile",
        "value": 1
    },
    {
        "id": "projectile_2",
        "name": "Shotgun",
        "description": "+2 Projectiles",
        "rarity": "epic",
        "icon": "➴",
        "type": "projectile",
        "value": 2
    },
    {
        "id": "regen_1",
        "name": "Life Bloom",
        "description": "+5 HP/s Regeneration",
        "rarity": "common",
        "icon": "❤",
        "type": "regen",
        "value": 5
    },
    {
        "id": "regen_2",
        "name": "Soul Siphon",
        "description": "+10 HP/s Regeneration",
        "rarity": "rare",
        "icon": "❤",
        "type": "regen",
        "value": 10
    },
    {
        "id": "lifesteal_1",
        "name": "Vampiric Touch",
        "description": "+5% Life Steal",
        "rarity": "rare",
        "icon": "🩸",
        "type": "lifesteal",
        "value": 0.05
    },
    {
        "id": "lifesteal_2",
        "name": "Blood Drinker",
        "description": "+10% Life Steal",
        "rarity": "epic",
        "icon": "🩸",
        "type": "lifesteal",
        "value": 0.1
    },
    {
        "id": "critical_1",
        "name": "Keen Edge",
        "description": "+5% Critical Chance",
        "rarity": "common",
        "icon": "✦",
        "type": "critical",
        "value": 0.05
    },
    {
        "id": "critical_2",
        "name": "Deadly Precision",
        "description": "+10% Critical Chance",
        "rarity": "rare",
        "icon": "✦",
        "type": "critical",
        "value": 0.1
    },
    {
        "id": "max_hp_1",
        "name": "Vigorous",
        "description": "+30 Max HP",
        "rarity": "common",
        "icon": "🛡",
        "type": "max_hp",
        "value": 30
    },
    {
        "id": "max_hp_2",
        "name": "Titan's Heart",
        "description": "+60 Max HP",
        "rarity": "rare",
        "icon": "🛡",
        "type": "max_hp",
        "value": 60
    },
    {
        "id": "elemental_fire",
        "name": "Flame Blade",
        "description": "Attacks inflict BURNING",
        "rarity": "rare",
        "icon": "🔥",
        "type": "elemental",
        "element": "fire"
    },
    {
        "id": "elemental_frost",
        "name": "Frost Edge",
        "description": "Attacks inflict SLOW",
        "rarity": "rare",
        "icon": "❄",
        "type": "elemental",
        "element": "frost"
    },
    {
        "id": "elemental_lightning",
        "name": "Storm Blade",
        "description": "Attacks CHAIN lightning",
        "rarity": "epic",
        "icon": "⚡",
        "type": "elemental",
        "element": "lightning"
    }
]

RARITY_COLORS = {
    "common": (200, 200, 200),
    "rare": (100, 180, 255),
    "epic": (180, 100, 220),
    "legendary": (255, 215, 0)
}


class UpgradeManager:
    """Manages mid-run upgrades (level up rewards)"""
    def __init__(self):
        self.current_choices = []
        self.player_upgrades = []
    
    def generate_choices(self, forced_rarity=None):
        """Generate 3 random upgrade options"""
        choices = []
        
        # Rarity weights
        rarity_weights = {
            "common": 60,
            "rare": 30,
            "epic": 10
        }
        
        for _ in range(3):
            # Pick rarity
            if forced_rarity:
                rarity = forced_rarity
            else:
                rarities = list(rarity_weights.keys())
                weights = list(rarity_weights.values())
                rarity = random.choices(rarities, weights=weights)[0]
            
            # Filter available upgrades by rarity
            available = [u for u in MID_RUN_UPGRADES 
                        if u["rarity"] == rarity and u not in choices]
            
            if available:
                upgrade = random.choice(available)
                choices.append(upgrade.copy())
        
        self.current_choices = choices
        return choices
    
    def select_upgrade(self, choice_idx, player):
        """Apply selected upgrade to player"""
        if 0 <= choice_idx < len(self.current_choices):
            upgrade = self.current_choices[choice_idx]
            player.apply_upgrade(upgrade)
            self.player_upgrades.append(upgrade)
            self.current_choices = []
            return True
        return False
    
    def reroll(self):
        """Reroll current choices (for future implementation with currency)"""
        self.generate_choices()


# Meta upgrade definitions
META_UPGRADES = {
    "max_hp": {
        "id": "max_hp",
        "name": "Vitality",
        "description": "+10 Max HP per level",
        "base_cost": 100,
        "cost_scaling": 1.5,
        "max_level": 20,
        "bonus_per_level": 10
    },
    "damage": {
        "id": "damage",
        "name": "Strength",
        "description": "+2 Base Damage per level",
        "base_cost": 100,
        "cost_scaling": 1.5,
        "max_level": 20,
        "bonus_per_level": 2
    },
    "speed": {
        "id": "speed",
        "name": "Agility",
        "description": "+5 Base Speed per level",
        "base_cost": 100,
        "cost_scaling": 1.5,
        "max_level": 20,
        "bonus_per_level": 5
    },
    "unlock_weapon_dagger": {
        "id": "unlock_weapon_dagger",
        "name": "Daggers",
        "description": "Unlock Dual Daggers class",
        "base_cost": 500,
        "cost_scaling": 1,
        "max_level": 1,
        "bonus_per_level": 0,
        "unlocks": "dagger",
        "depends": None
    },
    "unlock_weapon_greatsword": {
        "id": "unlock_weapon_greatsword",
        "name": "Greatsword",
        "description": "Unlock Heavy Knight class",
        "base_cost": 1000,
        "cost_scaling": 1,
        "max_level": 1,
        "bonus_per_level": 0,
        "unlocks": "greatsword",
        "depends": None
    },
    "unlock_weapon_staff": {
        "id": "unlock_weapon_staff",
        "name": "Mage Staff",
        "description": "Unlock Battle Mage class",
        "base_cost": 1500,
        "cost_scaling": 1,
        "max_level": 1,
        "bonus_per_level": 0,
        "unlocks": "staff",
        "depends": None
    },
    "unlock_zone_keep": {
        "id": "unlock_zone_keep",
        "name": "Fallen Keep",
        "description": "Unlock the second zone",
        "base_cost": 800,
        "cost_scaling": 1,
        "max_level": 1,
        "bonus_per_level": 0,
        "unlocks": ZONE_KEEP,
        "depends": None
    },
    "unlock_zone_abyss": {
        "id": "unlock_zone_abyss",
        "name": "Abyss Gate",
        "description": "Unlock the final zone",
        "base_cost": 2000,
        "cost_scaling": 1,
        "max_level": 1,
        "bonus_per_level": 0,
        "unlocks": ZONE_ABYSS,
        "depends": "unlock_zone_keep"
    },
    "unlock_ability_dash": {
        "id": "unlock_ability_dash",
        "name": "Shadow Dash",
        "description": "Unlock extended dash ability",
        "base_cost": 600,
        "cost_scaling": 1,
        "max_level": 1,
        "bonus_per_level": 0,
        "unlocks": "shadow_dash",
        "depends": None
    },
    "unlock_ability_berserk": {
        "id": "unlock_ability_berserk",
        "name": "Berserk Mode",
        "description": "Unlock berserk ability",
        "base_cost": 1200,
        "cost_scaling": 1,
        "max_level": 1,
        "bonus_per_level": 0,
        "unlocks": "berserk",
        "depends": None
    }
}


class MetaUpgradeManager:
    """Manages permanent meta-progression upgrades"""
    def __init__(self, save_data):
        self.save_data = save_data
        self.upgrades = {}
        
        # Load current levels from save
        for upgrade_id, upgrade in META_UPGRADES.items():
            key = f"{upgrade_id}_level"
            self.upgrades[upgrade_id] = save_data.get(key, 0)
    
    def get_current_level(self, upgrade_id):
        """Get current level of an upgrade"""
        return self.upgrades.get(upgrade_id, 0)
    
    def get_cost(self, upgrade_id):
        """Get cost for next level"""
        upgrade = META_UPGRADES.get(upgrade_id)
        if not upgrade:
            return 0
        
        current_level = self.get_current_level(upgrade_id)
        if current_level >= upgrade["max_level"]:
            return 0
        
        return int(upgrade["base_cost"] * (upgrade["cost_scaling"] ** current_level))
    
    def can_purchase(self, upgrade_id, save_data):
        """Check if upgrade can be purchased"""
        upgrade = META_UPGRADES.get(upgrade_id)
        if not upgrade:
            return False
        
        # Check dependencies
        if upgrade.get("depends"):
            if self.get_current_level(upgrade["depends"]) == 0:
                return False
        
        # Check level cap
        if self.get_current_level(upgrade_id) >= upgrade["max_level"]:
            return False
        
        # Check cost
        cost = self.get_cost(upgrade_id)
        if save_data["banked_souls"] < cost:
            return False
        
        return True
    
    def purchase(self, upgrade_id, save_data):
        """Purchase an upgrade"""
        if not self.can_purchase(upgrade_id, save_data):
            return False
        
        cost = self.get_cost(upgrade_id)
        save_data["banked_souls"] -= cost
        
        upgrade = META_UPGRADES[upgrade_id]
        self.upgrades[upgrade_id] += 1
        save_data[f"{upgrade_id}_level"] = self.upgrades[upgrade_id]
        
        # Apply unlocks
        if "unlocks" in upgrade:
            if upgrade_id == "unlock_zone_keep":
                if ZONE_KEEP not in save_data["unlocked_zones"]:
                    save_data["unlocked_zones"].append(ZONE_KEEP)
            elif upgrade_id == "unlock_zone_abyss":
                if ZONE_ABYSS not in save_data["unlocked_zones"]:
                    save_data["unlocked_zones"].append(ZONE_ABYSS)
        
        return True
    
    def get_bonus(self, stat_type):
        """Get total bonus for a stat"""
        bonus = 0
        for upgrade_id, level in self.upgrades.items():
            upgrade = META_UPGRADES.get(upgrade_id)
            if upgrade and upgrade["id"] == stat_type:
                bonus += level * upgrade.get("bonus_per_level", 0)
        return bonus
    
    def get_available_upgrades(self, save_data):
        """Get list of upgrades that can be purchased"""
        available = []
        for upgrade_id in META_UPGRADES:
            if self.can_purchase(upgrade_id, save_data):
                available.append(upgrade_id)
        return available
    
    def get_all_upgrades_with_status(self, save_data):
        """Get all upgrades with their purchase status"""
        result = []
        for upgrade_id, upgrade in META_UPGRADES.items():
            current_level = self.get_current_level(upgrade_id)
            cost = self.get_cost(upgrade_id)
            can_buy = self.can_purchase(upgrade_id, save_data)
            
            status = "purchased" if current_level >= upgrade["max_level"] else \
                    "available" if can_buy else "locked"
            
            result.append({
                "id": upgrade_id,
                "data": upgrade,
                "current_level": current_level,
                "cost": cost,
                "status": status
            })
        return result
