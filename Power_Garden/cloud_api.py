"""Small, session-independent bridge between the pixel interface and Python."""
from dataclasses import asdict
from model import Inputs, solve
from missions import MISSIONS, evaluate, observations


def solve_payload(supplied):
    if not isinstance(supplied, dict):
        raise ValueError('Expected a set of input values.')
    x = Inputs(**{key: float(value) for key, value in supplied.items()})
    result = solve(x)
    return {
        'inputs': asdict(x),
        'result': result,
        'missions': {
            name: {'description': description,
                   'checks': evaluate(name, result),
                   'observations': observations(name, result)}
            for name, description in MISSIONS.items()
        },
    }


def handle_packet(packet):
    """Evaluate a bounded batch; every response keeps its original request ID."""
    if not isinstance(packet, dict):
        raise ValueError('Expected a component request.')
    packet_id = packet.get('id')
    jobs = packet.get('jobs')
    if not isinstance(packet_id, str) or not 1 <= len(packet_id) <= 100:
        raise ValueError('Invalid request identifier.')
    if not isinstance(jobs, list) or not 1 <= len(jobs) <= 100:
        raise ValueError('Send between one and 100 operating points.')
    results = []
    seen = set()
    for job in jobs:
        if not isinstance(job, dict):
            raise ValueError('Invalid operating point request.')
        job_id = job.get('id')
        if not isinstance(job_id, str) or not 1 <= len(job_id) <= 100 or job_id in seen:
            raise ValueError('Invalid or repeated operating point identifier.')
        seen.add(job_id)
        try:
            body = solve_payload(job.get('inputs'))
            status = 200
        except (ValueError, TypeError, OverflowError) as exc:
            status, body = 400, {'error': str(exc)}
        results.append({'id': job_id, 'status': status, 'body': body})
    return {'id': packet_id, 'results': results}
