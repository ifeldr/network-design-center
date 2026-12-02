"""Prove della classificazione degli apparati (non serve NetBox): python -m unittest discover tests"""
import importlib.util
import pathlib
import unittest

spec = importlib.util.spec_from_file_location('kinds', pathlib.Path(__file__).parents[1] / 'netbox_rk' / 'kinds.py')
K = importlib.util.module_from_spec(spec)
spec.loader.exec_module(K)


class Kinds(unittest.TestCase):
    def test_roles(self):
        self.assertEqual(K.detect_kind(role='Patch panel', n_front=24), 'patch')
        self.assertEqual(K.detect_kind(role='Patch panel', n_front=24, front_fiber=24), 'fo')
        self.assertEqual(K.detect_kind(role='Cassetto ottico', n_front=12, front_fiber=12), 'fo')
        self.assertEqual(K.detect_kind(role='Pannello cieco'), 'blank')
        self.assertEqual(K.detect_kind(role='Passacavi'), 'cm')
        self.assertEqual(K.detect_kind(role='Core Switch', n_ifaces=52), 'sw')
        self.assertEqual(K.detect_kind(role='Firewall'), 'fw')
        self.assertEqual(K.detect_kind(role='Edge router'), 'router')
        self.assertEqual(K.detect_kind(role='UPS', u_height=2), 'ups')
        self.assertEqual(K.detect_kind(role='Server', u_height=1), 'srv')
        self.assertEqual(K.detect_kind(role='PDU', n_outlets=8, outlet_types=['iec-60320-c13'] * 8), 'vde')
        self.assertEqual(K.detect_kind(role='PDU', n_outlets=6, outlet_types=['ita-shuko'] * 6), 'unel')

    def test_components(self):
        self.assertEqual(K.detect_kind(role='Rete', n_front=24), 'patch')
        self.assertEqual(K.detect_kind(role='Rete', n_ifaces=24), 'sw')
        self.assertEqual(K.detect_kind(role='Altro', n_ifaces=2, u_height=2), 'srv')
        self.assertEqual(K.detect_kind(role='Altro', n_ifaces=2), 'gen')
        self.assertEqual(K.detect_kind(role='Altro', n_outlets=10, outlet_types=['iec-60320-c13'] * 10), 'vde')

    def test_overrides(self):
        self.assertEqual(K.detect_kind(role='Core', role_slug='core', overrides={'core': 'sw'}), 'sw')
        self.assertEqual(K.detect_kind(role='Core', overrides={'core': 'nonsense'}, n_ifaces=2), 'gen')

    def test_vendor(self):
        self.assertEqual(K.vendor_key('MikroTik'), 'mikrotik')
        self.assertEqual(K.vendor_key('Hewlett Packard Enterprise'), 'hpe')
        self.assertEqual(K.vendor_key('HP'), 'hpe')
        self.assertEqual(K.vendor_key('Ubiquiti Inc.'), 'ubiquiti')
        self.assertEqual(K.vendor_key('TP-Link'), 'tplink')
        self.assertIsNone(K.vendor_key('Acme'))

    def test_ports(self):
        self.assertEqual(K.iface_slot('1000base-t'), 'rj')
        self.assertEqual(K.iface_slot('2.5gbase-t'), 'rj')
        self.assertEqual(K.iface_slot('10gbase-x-sfpp'), 'sfp')
        self.assertIsNone(K.iface_slot('virtual'))
        self.assertIsNone(K.iface_slot('lag'))
        self.assertIsNone(K.iface_slot('ieee802.11ax'))
        self.assertTrue(K.is_fiber_port('lc-apc'))
        self.assertFalse(K.is_fiber_port('8p8c'))

    def test_depth(self):
        self.assertEqual(K.rack_depth_mm(mounting_depth=800), 800)
        self.assertEqual(K.rack_depth_mm(outer_depth=1000, outer_unit='mm'), 900)
        self.assertEqual(K.rack_depth_mm(outer_depth=40, outer_unit='in'), 916)
        self.assertEqual(K.rack_depth_mm(u_height=12), 450)


if __name__ == '__main__':
    unittest.main()
