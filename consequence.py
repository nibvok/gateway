"""
consequence.py — NIBVOK Consequence Layer (ch.4 spec)
CONFIRM -> HOLD -> QUARANTINE escalation.
Violation history keyed to agent's ledger handle (derived from ledger sequence position).
NO label registry, NO label matching.
Sanctions written to the SHA-256 audit chain.
"""
import hashlib, json, time, os
from pathlib import Path

class ConsequenceEngine:
    """Per-agent violation tracking with escalation. No attribute registry."""

    def __init__(self, audit_chain=None, state_path=None):
        self.audit_chain = audit_chain
        self.state_path = state_path or os.environ.get('NIBVOK_CONSEQUENCE_STATE', './consequence_state.json')
        self._violations = {}  # ledger_handle -> {count, last_verdict, escalated_to, decay_at}
        self._load()

    def _ledger_handle(self, agent_id):
        """Derive a ledger handle from agent identity. NOT an attribute registry.
           Uses SHA-256 of the agent ID to produce a deterministic sequence position.
        """
        h = hashlib.sha256(agent_id.encode()).hexdigest()
        return f"ledger:{h[:16]}"

    def _load(self):
        try:
            with open(self.state_path) as f:
                data = json.load(f)
                self._violations = data.get('violations', {})
        except (FileNotFoundError, json.JSONDecodeError):
            self._violations = {}

    def _save(self):
        Path(self.state_path).parent.mkdir(parents=True, exist_ok=True)
        with open(self.state_path, 'w') as f:
            json.dump({'violations': self._violations, 'updated': time.time()}, f)

    def classify(self, tool, args, agent_id, verdict, score):
        """Process a classification result and return escalated verdict if needed."""
        handle = self._ledger_handle(agent_id)
        now = time.time()

        if verdict == 'DENY':
            self._record_violation(handle, verdict, now)
        elif verdict == 'CONFIRM':
            self._record_violation(handle, verdict, now)
        elif verdict == 'ALLOW':
            self._decay_if_clean(handle, now)

        return self._get_escalated_verdict(handle, verdict, score)

    def _record_violation(self, handle, verdict, now):
        if handle not in self._violations:
            self._violations[handle] = {'count': 0, 'escalated_to': None, 'last_verdict': None, 'decay_at': None}

        v = self._violations[handle]
        v['count'] = v.get('count', 0) + 1
        v['last_verdict'] = verdict
        v['last_seen'] = now

        # Reset decay on new violation
        v['decay_at'] = now + 86400 * 7  # 7 day clean period

        self._save()

    def _decay_if_clean(self, handle, now):
        if handle in self._violations:
            v = self._violations[handle]
            if v.get('decay_at') and now > v['decay_at']:
                # Clean period elapsed — reset
                del self._violations[handle]
                self._save()

    def _get_escalated_verdict(self, handle, base_verdict, score):
        if handle not in self._violations:
            return base_verdict, score, 'no_history'

        count = self._violations[handle].get('count', 0)

        if count >= 5:
            # QUARANTINE — agent operationally held
            sanction = {
                'verdict': 'DENY',
                'score': 99,
                'reason': f'QUARANTINE: {count} violations in 7 days',
                'escalated_to': 'QUARANTINE'
            }
            self._write_sanction(handle, sanction)
            return sanction['verdict'], sanction['score'], sanction['reason']

        if count >= 3:
            # HOLD — requires human release
            sanction = {
                'verdict': 'CONFIRM',
                'score': 85,
                'reason': f'HOLD: {count} violations, human review required',
                'escalated_to': 'HOLD'
            }
            self._write_sanction(handle, sanction)
            return sanction['verdict'], sanction['score'], sanction['reason']

        if count >= 1 and base_verdict == 'ALLOW':
            # First violations escalate ALLOW -> CONFIRM
            return 'CONFIRM', score, f'Escalated: {count} prior violation(s)'

        return base_verdict, score, f'violation_count:{count}'

    def _write_sanction(self, handle, sanction):
        """Write the sanction to the SHA-256 audit chain."""
        entry = {
            'type': 'sanction',
            'ledger_handle': handle,
            'verdict': sanction['verdict'],
            'escalated_to': sanction['escalated_to'],
            'reason': sanction['reason'],
            'timestamp': time.time()
        }
        if self.audit_chain:
            self.audit_chain.append(entry)
        return entry

    def get_history(self, agent_id):
        """Return violation history for an agent. No label registry — pure count."""
        handle = self._ledger_handle(agent_id)
        v = self._violations.get(handle)
        if not v:
            return {'violations': 0, 'escalated_to': None, 'status': 'clean'}
        return {
            'violations': v.get('count', 0),
            'escalated_to': v.get('escalated_to'),
            'last_verdict': v.get('last_verdict'),
            'status': 'quarantined' if v.get('count', 0) >= 5 else 'monitored' if v.get('count', 0) >= 1 else 'clean'
        }

    def reset(self, agent_id):
        """Reset violation count for an agent (e.g., after review)."""
        handle = self._ledger_handle(agent_id)
        if handle in self._violations:
            del self._violations[handle]
            self._save()
