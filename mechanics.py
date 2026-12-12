"""Preprint screening calculation, N and mm. No physical parameter is calibrated.

Same small-deflection frame model for the original and guided keys. These
predictions only rank risks. Cut contact, stiction and layer failure need tests.
"""
from itertools import product
from pathlib import Path
import json

# Each beam runs from the rigid tip to a fixed root at positive x.
# The width is the in-plane bending dimension. Both ends rotate with their bodies.
MODELS = {"original": (42., (35.1,)), "guided": (56., (33.8, 36.8))}
WIDTH, HEIGHT = 1.2, 2.4
SLOPE = 3 / 3.6


def frame(model, modulus, load, engagement, width=WIDTH, thickness=HEIGHT):
    """Condense a planar frame to rotation, axial and transverse end motion.

    Positive load acts toward -x on the inner edge of the tip. Use the
    greatest eccentricity across the contact patch. Assume a rigid tip.
    """
    length, centers = MODELS[model]
    count = len(centers)
    center = sum(centers) / count
    offset = center - (32 - engagement)
    ea = modulus * width * thickness
    ei = modulus * width**3 * thickness / 12
    couple = ea * sum((v - center)**2 for v in centers)
    # With zero transverse force the tip translates by L|theta|/2.
    theta = load * offset * length / (count * ei + couple)
    lateral = theta * length / 2
    axial = load * length / (count * ea) + offset * theta
    # With no external moment, eliminate free rotation via a Schur complement.
    stiffness = (12 * count * ei - (6 * count * ei)**2 /
                 (4 * count * ei + couple)) / length**3
    return stiffness, lateral, axial


def screen(model, modulus=2000, mu=.2, engagement=1.35, hold=.35,
           drag=.9, spring_home=.45, spring_end=1.2, guide=.1, width=WIDTH, thickness=HEIGHT):
    """Conservative simultaneous loads. Nominal defaults are hypotheses."""
    k = frame(model, modulus, 0, engagement, width, thickness)[0]
    if mu * SLOPE >= 1:
        raise ValueError("wedge model singular")
    reverse = k * engagement * (SLOPE + mu) / (1 - mu * SLOPE)
    contact = drag + reverse
    _, opening, lag = frame(model, modulus, contact, engagement, width, thickness)
    peak = spring_end + guide + contact
    reserve = spring_home - guide - reverse
    # Euler-Bernoulli peak outer-fiber strain for an ideally guided end.
    strain = 3 * width * engagement / MODELS[model][0]**2
    gates = dict(backdrag=reverse < .2, holding=hold > reverse,
                 return_force=reserve > 0, drive_force=peak <= 5,
                 overlap=engagement - opening > .3, axial=lag <= .15)
    return dict(stiffness_N_mm=k, reverse_N=reverse, contact_N=contact,
                opening_mm=opening, overlap_mm=engagement-opening, lag_mm=lag,
                key_N=peak, return_margin_N=reserve, hold_margin_N=hold-reverse,
                ideal_guided_strain=strain if model == 'guided' else None,
                gates=gates, all_gates=all(gates.values()))


def contents():
    grid = list(product((1400, 2000, 2400), (.10, .20, .35), (.6, 1.35, 2.1)))
    result = dict(evidence="assumed inputs, linear sensitivity screen only")
    for model in MODELS:
        cases = [dict(E_MPa=e, mu=f, engagement_mm=d, **screen(model, e, f, d))
                 for e, f, d in grid]
        result[model] = dict(nominal=screen(model), cases=cases,
                             passing=sum(s['all_gates'] for s in cases))
    # Repeat the demanding corner with small dimensional changes. Keep
    # centerlines fixed. Gates refer to the mechanism, not the print machine.
    result['section_sensitivity'] = [
        dict(width_mm=w, thickness_mm=t, E_MPa=2400, mu=.35, engagement_mm=2.1,
             **screen('guided', 2400, .35, 2.1, width=w, thickness=t))
        for w, t in ((1.2, 2.4), (1.21, 2.4), (1.30, 2.5))]
    result['paired_sections'] = [
        dict(width_mm=w, thickness_mm=t, E_MPa=2000, mu=.35, engagement_mm=1.35,
             **screen('guided', 2000, .35, 1.35, width=w, thickness=t))
        for w, t in ((1.20, 2.40), (1.30, 2.50))]
    return result


if __name__ == '__main__':
    info = contents()
    for model in MODELS:
        print(model, info[model]['passing'], '/ 27 cases meet model gates')
        print(info[model]['nominal'])
    Path('builds/screen.json').write_text(json.dumps(info, indent=2) + '\n')
