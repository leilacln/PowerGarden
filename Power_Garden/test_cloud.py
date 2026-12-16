"""Cloud bridge regression checks. No Streamlit installation is required."""
import json
import unittest
from cloud_api import handle_packet, solve_payload


class CloudChecks(unittest.TestCase):
    def test_default_matches_local_model(self):
        data = solve_payload({})
        self.assertAlmostEqual(data['result']['net_kw'], 176.381685462983)
        self.assertEqual(len(data['missions']), 6)

    def test_batch_keeps_request_identity_and_errors(self):
        result = handle_packet({'id': 'batch', 'jobs': [
            {'id': 'a', 'inputs': {}},
            {'id': 'b', 'inputs': {'mass_flow': 0}},
            {'id': 'c', 'inputs': {'heat_kw': 450, 'eta_c': .95, 'eta_t': .95}},
        ]})
        self.assertEqual([r['id'] for r in result['results']], ['a', 'b', 'c'])
        self.assertEqual([r['status'] for r in result['results']], [200, 400, 200])
        checks = result['results'][2]['body']['missions']['Small heat budget']['checks']
        self.assertTrue(all(passed for _, passed in checks))

    def test_studies_fit_one_packet(self):
        jobs = [{'id': str(i), 'inputs': {'heat_kw': 1200*i/59}} for i in range(60)]
        result = handle_packet({'id': 'study', 'jobs': jobs})
        self.assertEqual(len(result['results']), 60)
        self.assertTrue(all(r['status'] == 200 for r in result['results']))

    def test_packets_are_bounded(self):
        for packet in [None, {}, {'id': 'x', 'jobs': []},
                       {'id': 'x', 'jobs': [{'id': str(i), 'inputs': {}} for i in range(101)]},
                       {'id': 'x', 'jobs': [{'id': 'dup', 'inputs': {}}, {'id': 'dup', 'inputs': {}}]}]:
            with self.assertRaises(ValueError):
                handle_packet(packet)

    def test_json_has_no_nonfinite_values(self):
        for point in [{}, {'heat_kw': 0}, {'eta_c': .95, 'eta_t': .95}]:
            json.dumps(solve_payload(point), allow_nan=False)

    def test_sessions_do_not_share_results(self):
        a = handle_packet({'id': 'same-id', 'jobs': [{'id': 'x', 'inputs': {'heat_kw': 700}}]})
        b = handle_packet({'id': 'same-id', 'jobs': [{'id': 'x', 'inputs': {'heat_kw': 300}}]})
        self.assertNotEqual(a['results'][0]['body']['result']['net_kw'], b['results'][0]['body']['result']['net_kw'])


if __name__ == '__main__':
    unittest.main()
