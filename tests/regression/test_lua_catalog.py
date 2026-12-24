"""Shared literal data must preserve pricing and reject executable expressions."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'tests' / 'reference_analyzer'))
from lua_catalog import read_table, load_catalog, load_recipes, load_item_names


class LuaDataTests(unittest.TestCase):
    def test_nested_literals_and_comments(self):
        result = read_table('-- note\nData = { [42] = { ["name"] = "A -- B", ["charges"] = 5, ["free"] = false }, }', 'Data')
        self.assertEqual(result['42'], {'name': 'A -- B', 'charges': 5, 'free': False})

    def test_no_execution_or_silently_skipped_characters(self):
        for text in ('Data = { [1] = os.execute("command") }', 'Data = { [1] = 2 + 3 }', 'Data = {} other = {}', 'Data = { [1] = 2, [1] = 3 }'):
            with self.subTest(text=text), self.assertRaises(ValueError):
                read_table(text, 'Data')

    def test_shared_data_and_recipe_dependencies(self):
        items, recipes = load_catalog(), load_recipes()
        self.assertTrue(items)
        self.assertTrue(recipes)
        for item in items.values():
            self.assertIsInstance(item['name'], str)
            self.assertGreater(item['charges'], 0)
        for item_id, recipe in recipes.items():
            self.assertIn(item_id, items)
            for route in recipe.get('routes', [recipe]):
                self.assertGreater(route['yield'], 0)
                for part in route['ingredients']:
                    self.assertIn(str(part['item']), items)
                    self.assertGreater(part['quantity'], 0)

    def test_supplemental_names(self):
        names = load_item_names()
        self.assertTrue(names)
        for item_id, name in names.items():
            self.assertGreater(int(item_id), 0)
            self.assertIsInstance(name, str)
            self.assertTrue(name)

    def test_bop_vendor_metadata_and_rune_policy(self):
        items = load_catalog()
        excluded = {key: value for key, value in items.items() if value.get('auction') is False}
        self.assertEqual(len(excluded), 120)
        vendors = [value for value in excluded.values() if 'vendorCopper' in value]
        self.assertEqual(len(vendors), 40)
        for value in vendors:
            self.assertIs(value['auction'], False)
            self.assertGreater(value['vendorCopper'], 0)
            self.assertGreaterEqual(value['vendorBuyCount'], 1)
        self.assertEqual(items['8529']['vendorCopper'], 700)
        self.assertEqual(items['8529']['vendorBuyCount'], 5)
        self.assertEqual(items['18284']['vendorCopper'], 1500)
        self.assertEqual(items['18284']['vendorBuyCount'], 1)
        self.assertEqual(items['12662']['fixedCopper'], 0)
        self.assertNotIn('vendorCopper', items['12662'])
        self.assertFalse(items['12662'].get('free', False))

    def test_recipe_bop_items_excluded_but_materials_searchable(self):
        items, recipes = load_catalog(), load_recipes()
        for item_id, recipe in recipes.items():
            if recipe.get('label') in ('Survival craft', 'Blacksmithing craft', 'Alchemy craft', 'Enchanting craft', 'Cooking craft', 'First Aid craft', 'Engineering craft', 'Engineering craft (minimum displayed yield)'):
                self.assertIsNot(items[item_id].get('auction'), False)
            else:
                self.assertIs(items[item_id]['auction'], False)
                if recipe.get('label') != 'NPC reagents (base crafting cost)':
                    self.assertTrue(items[item_id]['bop'])
            for route in recipe.get('routes', [recipe]):
                for part in route['ingredients']:
                    material = items[str(part['item'])]
                    self.assertFalse(material.get('free', False))
                    if 'vendorCopper' in material:
                        self.assertIs(material.get('auction'), False)
                    elif str(part['item']) not in recipes:
                        self.assertIsNot(material.get('auction'), False)

    def test_tea_identity_and_grapes(self):
        items, recipes = load_catalog(), load_recipes()
        self.assertEqual(items['15723']['fixedCopper'], 0)
        self.assertNotIn('15723', recipes)
        self.assertEqual(items['61675']['name'], 'Nordanaar Herbal Tea')
        self.assertIs(items['61675']['auction'], False)
        self.assertEqual(recipes['61675']['ingredients'], [{'item': 61198, 'quantity': 1}])
        self.assertEqual(recipes['61675']['yield'], 5)
        self.assertEqual(items['42157']['name'], 'Sour Northwind Grapes')
        self.assertIsNot(items['42157'].get('auction'), False)

    def test_actual_zanza_routes(self):
        items, recipes = load_catalog(), load_recipes()
        routes = recipes['19858']['routes']
        self.assertEqual(len(routes), 12)
        for route in routes:
            self.assertEqual(route['yield'], 1)
            self.assertTrue(route['label'])
            self.assertTrue(all(part['quantity'] == 1 for part in route['ingredients']))
        self.assertEqual([[p['item'] for p in route['ingredients']] for route in routes[:3]],
                         [[19698, 19699, 19700], [19701, 19702, 19703], [19704, 19705, 19706]])
        self.assertEqual([route['ingredients'][0]['item'] for route in routes[3:]], list(range(19707, 19716)))
        for item in ['20079', '20080', '20081']:
            self.assertEqual(recipes[item]['ingredients'], [{'item': 19858, 'quantity': 1}])
        for item in range(19698, 19716):
            self.assertTrue(items[str(item)]['ingredient'])
            self.assertIsNot(items[str(item)].get('auction'), False)

    def test_blasted_lands_and_juju_exchange_data(self):
        items, recipes = load_catalog(), load_recipes()
        expected = {
            '8410': (1, [(8391, 3), (8392, 2), (8393, 1)]),
            '8412': (1, [(8393, 3), (8396, 2), (8392, 1)]),
            '8423': (1, [(8394, 4), (8396, 2)]),
            '8424': (1, [(8396, 4), (8391, 2)]),
            '12450': (3, [(12430, 3)]), '12451': (3, [(12431, 3)]),
            '12455': (3, [(12432, 3)]), '12457': (3, [(12434, 3)]),
            '12458': (3, [(12433, 3)]), '12459': (3, [(12435, 3)]),
            '12460': (3, [(12436, 3)]),
        }
        for item_id, (output, parts) in expected.items():
            with self.subTest(item=item_id):
                self.assertTrue(items[item_id]['bop'])
                self.assertIs(items[item_id]['auction'], False)
                self.assertEqual(recipes[item_id]['yield'], output)
                self.assertEqual([(p['item'], p['quantity']) for p in recipes[item_id]['ingredients']], parts)
                for material, _ in parts:
                    self.assertTrue(items[str(material)]['ingredient'])
                    self.assertIsNot(items[str(material)].get('auction'), False)
        self.assertEqual(items['8424']['name'], 'Gizzard Gum')
        for item_id in ['11563', '11564', '11566', '11567']:
            self.assertEqual(recipes[item_id]['yield'], 6)

    def test_new_consumables_and_conjured_policy(self):
        items = load_catalog()
        for item_id in [6714,18588,42129,42233,42125,42126,42128,42127,7965,42229,3387,6149,13446,55048,61175]:
            item = items[str(item_id)]
            self.assertIsNot(item.get('auction'), False)
            self.assertFalse(item.get('free', False))
        self.assertEqual(items['13724']['vendorCopper'], 1200)
        self.assertEqual(items['13724']['vendorBuyCount'], 5)
        self.assertFalse(items['13724'].get('bop',False))
        self.assertEqual(items['13180']['fixedCopper'], 0)
        self.assertIs(items['13180']['auction'],False)
        for item_id in ['8079','8008']:
            self.assertTrue(items[item_id]['free'])
            self.assertIs(items[item_id]['auction'],False)
        scrolls = [item for item in items.values() if __import__('re').fullmatch(r'Scroll of (Agility|Intellect|Protection|Spirit|Stamina|Strength)( II| III| IV)?',item['name'])]
        self.assertEqual(len(scrolls),24)
