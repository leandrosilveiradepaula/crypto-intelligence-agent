"""Register already-existing owner-local post-cutoff data, never collect it."""
import argparse,json,os
from pathlib import Path
from crypto_intelligence_agent.j3_cross_followup_requests_d663 import register_source
from crypto_intelligence_agent.j3_cross_margin_d660 import require

def main(argv=None):
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--source-plan-sha256",required=True)
    p.add_argument("--confirm-local-successor-registration",action="store_true")
    a=p.parse_args(argv)
    require(a.confirm_local_successor_registration,"explicit registration")
    os.umask(0o077)
    print(json.dumps(register_source(Path("/home/cia-probe/agent"),a.source_plan_sha256),sort_keys=True))
    return 0

if __name__=="__main__":raise SystemExit(main())
