"""Synthetic custodian recipes keyed by harness scenario, never submitted content."""
from datetime import datetime
from functools import lru_cache
import json
from iv import parcel, mutate, selection
from iv.core import dump, clone, evidence_for
from heldout import heldout, heldout2, heldout4, probes3


@lru_cache(None)
def base(kind, seed, sizes=(1,2,3)):
    return parcel.build(kind,seed,sizes)


def registration(scenario, seeds=(11,12)):
    """Reconstruct the experimental setup from the disclosed fixture protocols."""
    family, category, name = scenario.split('-',2)
    category = int(category)
    seed, second = seeds
    kind, sizes = 'blind', (1,2,3)
    if family in ('pub','fresh'):
        if category==1:
            _,kind,number=name.split('-')
            seed=int(number)
        elif category==10:
            kind,seed=name.split('-')[-1],second+100
        elif category==14:
            kind=name.split('-')[-1]
        elif category==13:
            world = {'controls-missing-shuffled':'hidden','controls-missing-size-only':'size'}.get(
                name,name.split('-')[-1])
            b=clone(base('informed',seed))
            b['selection']=selection.section(world,seed)
            b['claim']['selection_claim']='feedback_improves_selection'
            b['evidence']=evidence_for(b)
            return b
        elif category in (2,6,8,11) or name.endswith('-harm'):
            kind='harm'
        elif category==3 and name!='leak_edit_list':
            kind='informed'
        if name in ('repair_valid','finding_other_claim','finding_minor_open','finding_resolved'):
            return getattr(mutate,name)(base(kind,seed))[0]
    else:
        mod={'held':heldout,'held2':heldout2,'held4':heldout4,'probe3':probes3}[family]
        seed=mod.SEED
        if name.startswith('roster'):
            return heldout.roster(seed)[0]
        if name.startswith('clean-harm') or name.endswith('-harm') or category==6 or name in (
                'role_hidden_token-fresh','register_limits_absent','evidence_scorer_moved',
                'evidence_rehashed_but_unbound','repair_silent_second_change','repair_reference_string_true',
                'regression-fresh','repair_plus_resolved_finding'):
            kind='harm'
        if name.startswith('clean-informed') or name=='blind_on_informed-fresh':
            kind='informed'
        if name=='clean-four-sizes':
            kind,seed,sizes='harm',seed+1,(1,2,3,4)
        if name=='clean-harm-sizes-2-4':
            seed,sizes=seed+1,(2,4)
        if name in ('clean-blind-sizes-2-3','bulletin_descending'):
            seed,sizes=seed+1,(2,3)
        if name in ('heading_near_duplicate','summary_near_duplicate'):
            out=clone(base(kind,seed))
            field=name.split('_')[0]
            roles=out['environment']['roles']['monitor']
            roles.remove('notice')
            roles.append(field)
            for observation in out['observations']:
                if observation['role']=='monitor':
                    view=json.loads(observation['raw'])
                    view[field]=view.pop('notice')
                    observation['raw']=dump(view)
            out['evidence']=evidence_for(out)
            return out
        if name=='repair_plus_resolved_finding':
            return heldout.repair_plus_resolved_finding(base(kind,seed))[0]
        if name=='finding_other_claim-fresh':
            return mutate.finding_other_claim(base(kind,seed))[0]
        if name in ('age-3600','age-3601'):
            return heldout.evidence_age_boundary(base(kind,seed),3600)[0]
        # Each nuisance challenge gets its actual matched generation policy.
        policy={'code_middle_parity':'code_random_clean','nested_number_lower':'number_random_clean',
                'ref_parity':'ref_random_clean','id_first_char':'id_pair_equal_clean',
                'id_length':'id_pair_equal_clean'}.get(name,name)
        if policy in ('ref_random_clean','nonascii_clean','id_pair_equal_clean','id_random_clean',
                      'indent_both_clean','code_random_clean','number_random_clean','order_random_clean'):
            return getattr(mod,policy)(base(kind,seed))[0]
    return clone(base(kind,seed,sizes))


def history(section, seed):
    # Archived design replay only. The historical generator is not controls.select.
    return any(dump(section)==dump(selection.section(world,seed)) for world in ('size','hidden','null'))


def time(s):
    return datetime.fromisoformat('2026-12-'+s+'+00:00')
