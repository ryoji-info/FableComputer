# fc7_data.py - every number that the scale drawings of Part VII show, with its source beside it.
#
#   from fc7_data import V            V('sheet_length') -> 770.0
#   python fc7_data.py <folder>       compares every number with the stored file it comes from (<folder> holds model2\ and model3\)
#   python fc7_data.py <folder> md    the same, and prints the table for FIGURES.md
#
# Kinds of entries:
#   J  a number out of a JSON file: file and key (the parts of the key are separated by ' / ')
#   T  a number out of a text: file and the words of that text around the number
#   A  arithmetic on other entries: the rule is written down and worked out again by the check
#   L  layout of the drawing: a length that is drawn but is in no model (why it was taken is written beside it)
# Lengths in nm.  "m" = as modelled, "b" = as to be built (every length along the arm times 0.76, the width stays).
# _85 and _40: friction times of 0.85 ps and 0.40 ps.
import json, os, sys

OC3 = 'model3/physics/outer_components3.json'      # numbers of the outer components and sizes of the arm A85S (round 3's physics check)
R3 = 'model3/physics/REPORT.md'
R2 = 'model2/physics/REPORT.md'
S2 = 'model2/physics/sources.md'
S3 = 'model3/physics/sources.md'
P3 = 'model3/common/plan3_values.json'
PL3 = 'model3/PLAN3.md'
PL2 = 'model2/PLAN2.md'
C3 = 'model3/first/cell4.py'                      # the first code (the second code has the same clock window: model3/second/cell4.py, EDGE = 4.0)
P2N = 'model3/physics/p2_numbers.py'              # the receiver that the physics check assumes

N = {}


def J(name, value, unit, key, file=OC3, note=''):
    N[name] = dict(kind='J', value=value, unit=unit, file=file, key=key, note=note)


def T(name, value, unit, words, file, note=''):
    N[name] = dict(kind='T', value=value, unit=unit, file=file, words=words, note=note)


def A(name, unit, rule, fn, digits=None, note=''):
    N[name] = dict(kind='A', value=(round(fn(), digits) if digits is not None else fn()), unit=unit, rule=rule, fn=fn, digits=digits, note=note)


def L(name, value, unit, why):
    N[name] = dict(kind='L', value=value, unit=unit, why=why)


def V(name):
    return N[name]['value']


# ------------------------------------------------------------------ 1. the arm A85S: lengths along the arm (D1, D2)
_S = 'arm_A85S_with_strips / sizes_nm / '
for nm, key in (('inner_S', 'inner_S_gate'), ('gap', 'gap_between_S_gates'), ('outer_S', 'outer_S_gate_each'), ('sheet_length', 'sheet'),
                ('contact', 'side_contact_along_the_arm'), ('strip', 'strip_each'), ('slit', 'slit_between_strip_and_clock_gate'),
                ('clock_half', 'clock_gate_half_each'), ('clock_ends_before', 'clock_gate_ends_before_the_end_of_the_arm')):
    vals = dict(inner_S=(480.0, 365), gap=(60.0, 46), outer_S=(85.0, 65), sheet_length=(770.0, 585), contact=(160.0, 122), strip=(60.0, 46),
                slit=(10.0, 8), clock_half=(315.0, 239), clock_ends_before=(70.0, 53))[nm]
    J(nm, vals[0], 'nm', _S + 'as_modelled / ' + key)
    J(nm + '_b', vals[1], 'nm', _S + 'as_to_be_built / ' + key)
J('width', 686, 'nm', _S + 'width_of_the_sheet', note='not scaled')
J('factor', 0.76, '', _S + 'as_to_be_built / factor')
# edges from the middle of the arm, as modelled (these place everything in D1 and D2)
_E = 'arm_A85S_with_strips / edges_nm_from_the_middle / as_modelled / '
J('e_half', 385.0, 'nm', _E + 'half_length_of_the_sheet')
J('e_inner', [-240.0, 240.0], 'nm', _E + 'inner_S_gate')
J('e_gap', [240.0, 300.0], 'nm', _E + 'gap_right')
J('e_outer', [300.0, 385.0], 'nm', _E + 'outer_S_gate_right')
J('e_clock', [0.0, 315.0], 'nm', _E + 'clock_gate_right_half')
J('e_slit', [315.0, 325.0], 'nm', _E + 'slit_right')
J('e_strip', [325.0, 385.0], 'nm', _E + 'strip_right')
J('e_contact', [-80.0, 80.0], 'nm', _E + 'side_contacts')
# heights above the sheet
_H = 'arm_A85S_with_strips / edges_nm_from_the_middle / heights_nm / '
J('h_top', 5, 'nm', _H + 'strip_and_clock_gate_lower_face', note='5 nm of hBN between sheet and clock gate / strips')
J('h_sheet', 0, 'nm', _H + 'sheet')
J('h_S', -5, 'nm', _H + 'S_gates_upper_face', note='5 nm of hBN between sheet and S gates')
J('h_back', -10, 'nm', _H + 'back_gate_under_the_gap', note='5 nm below the S gates; the model gives the S gates no thickness')
T('edge_width', 10, 'nm', 'every edge 10 nm wide', PL3)
T('middle_step', 10, 'nm', 'in the model a smooth step 10 nm wide, 10 to 90 percent', OC3, note='the clock voltage changes its sign over this length at the middle; drawn as a slit')
J('contact_R', 150, 'ohm um', 'side_contacts / resistance_ohm_um')

# ------------------------------------------------------------------ 2. levels and clocks (D2, D3)
_B = 'arm_A85 / levels / '
J('bit0_Si', -0.2, 'of the rest density', _B + 'bit0 / Si', P3)
J('bit0_So', 1.0, 'of the rest density', _B + 'bit0 / SoL', P3)
J('bit1_Si', 1.0, 'of the rest density', _B + 'bit1 / Si', P3)
J('bit1_So', 0.2, 'of the rest density', _B + 'bit1 / SoL', P3)
J('clock_85', 0.26, '', 'arm_A85S_with_strips / nominal_clock / 0.85_ps')
J('clock_40', 0.375, '', 'arm_A85S_with_strips / nominal_clock / 0.40_ps')
J('between_arms', 200, 'nm', 'strip_over_several_arms / space_between_two_arms_for_a_drawing_nm / value', note='a reading taken for the drawing, not run')

# ------------------------------------------------------------------ 3. the outer components (D3): arm A85S as to be built, hot electrons, 2.5 ps of cooling
for f, ff in (('85', '0.85'), ('40', '0.40')):
    c = 'arm_A85S_with_strips / clock_and_wave / friction_%s_ps / as_to_be_built / collision_rate_in_proportion_to_the_electron_temperature / ' % ff
    k = c + 'cooling_2.5_ps / '
    J('clock_mV_' + f, {'85': 104.4, '40': 150.6}[f], 'mV', c + 'peak_voltage_on_each_half_mV')
    J('power_bit0_' + f, {'85': 16.7, '40': 23.9}[f], 'uW', k + 'bit_0 / power_uW')
    J('power_bit1_' + f, {'85': 24.9, '40': 44.8}[f], 'uW', k + 'bit_1 / power_uW')
    J('power_two_arms_' + f, {'85': [33.5, 41.6, 49.7], '40': [47.9, 68.8, 89.6]}[f], 'uW', k + 'power_uW_of_two_arms_for_input_bits_00_01_11')
    J('T_bit0_' + f, {'85': 568.0, '40': 624.0}[f], 'K', k + 'bit_0 / electrons_K / mean')
    J('T_bit1_' + f, {'85': 619.0, '40': 726.0}[f], 'K', k + 'bit_1 / electrons_K / mean')
    J('heat_bit0_' + f, {'85': 4.17, '40': 5.96}[f], 'kW/cm^2', k + 'bit_0 / heat_kW_per_cm2')
    J('heat_bit1_' + f, {'85': 6.19, '40': 11.2}[f], 'kW/cm^2', k + 'bit_1 / heat_kW_per_cm2')
    s = 'strip_over_several_arms / friction_%s_ps / 2_arms / ' % ff
    J('level_0p2_' + f, {'85': 20.8, '40': 14.0}[f], 'mV', s + 'strip_not_held_step_between_two_levels_peak_mV / with_200_nm_between_two_arms / load_0p2_fF')
    J('level_0p5_' + f, {'85': 14.0, '40': 9.43}[f], 'mV', s + 'strip_not_held_step_between_two_levels_peak_mV / with_200_nm_between_two_arms / load_0p5_fF')
    J('strip_ohm_' + f, 384.0, 'ohm', s + 'strip_reactance_as_a_source_ohm_at_1_THz / with_200_nm_between_two_arms')
    g = 'stage_that_writes_back / friction_%s_ps / voltage_gain_needed / with_200_nm_between_two_arms / ' % ff
    J('gain_0p2_' + f, {'85': 22.1, '40': 32.8}[f], '', g + 'load_0p2_fF')
    J('gain_0p5_' + f, {'85': 32.8, '40': 48.7}[f], '', g + 'load_0p5_fF')
    J('source10_two_arms_' + f, {'85': 297.0, '40': 607.0}[f], 'uW', 'gate_of_three_arms / one_clock_line_for_all_arms / friction_%s_ps / source_10_ohm_per_half / 2_arms / available_power_uW' % ff)
    e = 'reader_with_several_thresholds / all_errors_together / friction_%s_ps / 3_levels / ' % ff
    J('F_pub_0p2_' + f, {'85': 5.42, '40': 3.95}[f], '', e + '0p2_fF / published / F_settings_exact')
    J('F_pub_0p5_' + f, {'85': 4.04, '40': 2.84}[f], '', e + '0p5_fF / published / F_settings_exact')
    J('wrong_off_0p2_' + f, {'85': 6e-06, '40': 0.002}[f], 'per read', e + '0p2_fF / published / wrong_per_read_settings_off')
    J('wrong_off_0p5_' + f, {'85': 0.0008, '40': 0.03}[f], 'per read', e + '0p5_fF / published / wrong_per_read_settings_off')
    J('arms_fJ_' + f, {'85': 0.814, '40': 1.13}[f], 'fJ', 'energy_per_operation / arms_fJ / friction_%s_ps / accumulator_or_half_adder' % ff)
# the clock voltage that a strip picks up from the gate half beside it (revision of 25 December 2026): share of that voltage, and millivolts (peak)
for c, v in (('0p2', 0.146), ('0p5', 0.098)):
    J('clock_share_' + c, v, 'of the voltage of the gate half', 'strip_over_several_arms / friction_0.85_ps / 2_arms / share_of_the_clock_voltage_on_a_strip_that_is_not_held / with_200_nm_between_two_arms / load_%s_fF' % c,
      note='the same at 0.40 ps; field calculation, p2_field.out: strip 46 nm, slit 8 nm, "n 2, 200 nm"')
    for f in ('85', '40'):
        A('clock_on_strip_%s_%s' % (c, f), 'mV', 'clock_share_%s x clock_mV_%s' % (c, f), lambda c=c, f=f: V('clock_share_' + c) * V('clock_mV_' + f), 1)
J('lattice_T', 353.0, 'K', 'assumptions / sheet_temperature_K')
J('clock_on', 11.6, 'ps', 'arm_A85S_with_strips / clock_and_wave / on_for_ps')
J('slot', 14.49, 'ps', 'arm_A85S_with_strips / clock_and_wave / slot_ps')
J('read_ends', 10.6, 'ps', 'arm_A85S_with_strips / clock_and_wave / read_ends_ps_after_slot_start')
J('stage_time', 2.01, 'ps', 'stage_that_writes_back / times / time_between_read_and_edge_ps')
J('edge_ps', 1.48, 'ps', 'S_gates / edge_ps')
T('clock_edge_units', 4.0, 'time units', 'def window(t, nslots, on=0.8, edge=4.0)', C3, note='raised-cosine edges of the clock burst')
T('time_unit_ps', 0.24735, 'ps', 'Units: length 576.62 nm, time 0.24735 ps', C3)
A('clock_edge_ps', 'ps', 'clock_edge_units x time_unit_ps', lambda: V('clock_edge_units') * V('time_unit_ps'), 2)
J('Si_volts', [158.0, 617.0], 'mV', 'S_gates / inner / volts_above_the_side_contact_mV')
J('So_volts', [617.0, 319.0], 'mV', 'S_gates / outer_each / volts_above_the_side_contact_mV')
J('Si_step', 459.0, 'mV', 'S_gates / inner / step_bit0_to_bit1_mV')
J('So_step', -298.0, 'mV', 'S_gates / outer_each / step_bit0_to_bit1_mV')
J('Si_charge', 1.25, 'fC', 'S_gates / inner / as_to_be_built / charge_fC')
J('So_charge', -0.145, 'fC', 'S_gates / outer_each / as_to_be_built / charge_fC')
J('Si_current', 0.847, 'mA', 'S_gates / inner / as_to_be_built / mean_current_in_the_edge_mA')
J('So_current', -0.0978, 'mA', 'S_gates / outer_each / as_to_be_built / mean_current_in_the_edge_mA')
J('contact_ohm', 617.0, 'ohm', 'side_contacts / as_to_be_built / both_together_ohm')
J('contact_charge', 0.368, 'fC', 'side_contacts / as_to_be_built / charge_into_the_sheet_bit0_to_bit1_fC')
J('contact_current', 0.248, 'mA', 'side_contacts / as_to_be_built / mean_current_in_the_edge_mA')
J('contact_RC', 2.08, 'ps', 'side_contacts / as_to_be_built / resistance_times_capacitance_ps')
J('stage_pJ', [22, 38], 'pJ', 'energy_per_operation / stage_pJ_per_decision')
J('stage_W', 1.0, 'W', 'energy_per_operation / stage_power_W')
J('bias_kohm', 3, 'kohm', 'strip_over_several_arms / bias_of_the_strip', note='"for example a resistor of a few kiloohm ... (3 kiloohm and 1 fF: 3 ps; inferred, not run)"')

# published devices, as the physics reports quote them (reference numbers of model2/physics/sources.md: R2-n, of model3/physics/sources.md: R3-n)
T('pub_diode_mW', 2.0, 'mW', '2 mW at 1 THz at room temperature (source 10)', R2, 'R2-10')
T('pub_rtd_uW', 20, 'uW', 'about 20 uW for one at 1 THz', R2, 'R2-11')
T('pub_photo_uW', 10.9, 'uW', '10.9 uW at 1.04 THz (source 14)', R2, 'R2-14')
T('pub_mod_GHz', 30, 'GHz', 'tunnelling-diode oscillators have been modulated up to 30 GHz', R2, 'R2-11')
T('pub_line_dB', [1.1, 8.6], 'dB/mm', '1.1 to 3.4 dB/mm (single wire, Goubau) or 5.9 to 8.6 dB/mm (coplanar)', R2, 'R2-13')
T('pub_line_graphene', 1, '', 'THz pulses have been brought to and read from encapsulated graphene in lines on the same chip (sources 15 and 16)', R2, 'R2-15, R2-16')
T('pub_line_K', [77, 300], 'K', 'on-chip THz spectroscopy, 77 to 300 K', S2, 'R2-15: temperature of the graphene beside the line')
T('pub_line_cold_K', 4, 'K', 'conversion 30 to 35 %, at 4 K', 'model/physics/sources.md', 'R2-16')
T('pub_no_burst', 1.5, 'ps', 'No published 1-THz source with edges of about 1.5 ps was found', R2, 'behind the words "none found"; the edge that the figure asks for is clock_edge_ps')
T('pub_sel_Gbit', 212, 'Gbit/s', 'selector 212 Gbit/s, 0.24 to 0.73 V, 0.5 to 0.8 W (26)', R2, 'R2-26')
T('pub_sel_V', [0.24, 0.73], 'V', 'selector 212 Gbit/s, 0.24 to 0.73 V, 0.5 to 0.8 W (26)', R2, 'R2-26; between two outputs of opposite sign: next entry')
T('pub_sel_mV_diff', [240, 730], 'mV', '0.5 W at 240 mV and 0.8 W at 730 mV of differential output', S2, 'R2-26')
T('pub_step_ps', 0.68, 'ps', 'step of 3.7 V in 0.68 ps, but not switched by data (22)', R2, 'R2-22')
T('pub_step_V', 3.7, 'V', 'step of 3.7 V in 0.68 ps, but not switched by data (22)', R2, 'R2-22')
T('pub_no_edge', 1.48, 'ps', 'edges of 1.48 ps that carry data were not found', R2)
T('pub_mixer_dB', 9.25, 'dB', 'Schottky diodes at 0.85 THz: 9.25 dB lost, 2660 K, 1 to 2 mW of clock (20)', R2, 'R2-20')
T('pub_mixer_THz', 0.85, 'THz', 'Schottky diodes at 0.85 THz: 9.25 dB lost, 2660 K, 1 to 2 mW of clock (20)', R2, 'R2-20')
T('pub_mixer_mW', [1, 2], 'mW', 'Schottky diodes at 0.85 THz: 9.25 dB lost, 2660 K, 1 to 2 mW of clock (20)', R2, 'R2-20')
T('pub_mixer_form', 60, 'nm', 'it is built in waveguide, not on a strip 60 nm long', R2)
T('pub_amp_GHz', 241, 'GHz', 'InP, 241 GHz bandwidth, 10 dBm (28)', R2, 'R2-28')
T('pub_ff_Gbit', 90, 'Gbit/s', 'flip-flop at 90 Gbit/s, 0.5 W (27)', R2, 'R2-27')
T('pub_rate', 69, 'GHz', 'yes for the rate of 69 GHz', R2)
T('pub_conv_low', 35, 'GS/s', '4-bit flash, SiGe | 35 GS/s | 3.7 at 8 GHz', R3, 'R3-3: the slowest of the three converters of the paper (35, 90 and 128 GS/s)')
T('pub_conv_high', 128, 'GS/s', 'two 5-bit flash converters in turn, SiGe | 128 GS/s | 4 bits up to 32 GHz', R3, 'R3-2: the fastest of them; the report\'s text says "35 to 130", its table holds no whole converter above 128')
T('amp_NF_dB', 10, 'dB', 'amplifier with 10 dB noise figure at 50 ohm', P2N, 'assumed by the physics check, not a published amplifier')
T('pub_comp', 40, 'GS/s', 'one comparator, SiGe | 40 GS/s | | below 10 mV | 28 mW | 36', R3, 'R3-36; not in a figure')
T('pub_stage_ps', [9, 26], 'ps', 'The stage has 2.0 ps and needs 9 to 26 ps', R3)
T('pub_stage_no', 2, 'ps', 'Beyond what exists: the whole stage in 2 ps', R2)

# ------------------------------------------------------------------ 4. layout of the drawing: in no model
L('t_top', 20.0, 'nm', 'thickness of the metal of clock gate and strips: 20 nm is the value for which the physics check works out the resistance of a strip (p2_line.out); the model gives no thickness')
L('t_S', 1.0, 'nm', 'thickness of the S gates: 1 nm, as in the field calculation of the physics check; the model gives no thickness')
L('t_back', 20.0, 'nm', 'thickness of the back gate: free')
L('t_cont', 3.0, 'nm', 'height of the metal of a side contact: free; it has to fit between the two levels of gates, 10 nm apart')
L('t_sheet', 0.34, 'nm', 'graphene is drawn as a line 0.34 nm thick (spacing of the layers in graphite)')
L('slit_mid', 10.0, 'nm', 'slit between TL and TR: the model has a step of the clock voltage there, 10 nm wide (10 to 90 percent)')
L('cont_out', 60.0, 'nm', 'how far the metal of a side contact is drawn beyond the edge of the sheet: free')
L('run_on', 40.0, 'nm', 'how far the gates are drawn beyond the edge of the sheet in D1: free')


# ------------------------------------------------------------------ the check
def _walk(o, key):
    for p in key.split(' / '):
        o = o[p]
    return o


def _norm(s):
    return ' '.join(s.replace('`', '').split())


def check(base, md=False):
    """every number against the file it comes from; returns the number of differences"""
    cache, bad, rows = {}, 0, []
    for name, e in N.items():
        ok, src = None, ''
        if e['kind'] in 'JT':
            p = os.path.join(base, *e['file'].split('/'))
            if p not in cache:
                txt = open(p, encoding='utf-8').read()
                cache[p] = (txt, json.loads(txt) if p.endswith('.json') else None, _norm(txt))
        if e['kind'] == 'J':
            got = _walk(cache[p][1], e['key'])
            if isinstance(got, str):                                    # a number inside a sentence
                ok = str(e['value']) in got
            else:
                ok = got == e['value']
            src = '%s: %s' % (e['file'], e['key'])
        elif e['kind'] == 'T':
            ok = _norm(e['words']) in cache[p][2]
            nums = e['value'] if isinstance(e['value'], list) else [e['value']]
            ok = ok and all(('%g' % v) in e['words'] for v in nums)
            src = '%s: "%s"' % (e['file'], e['words'])
        elif e['kind'] == 'A':
            v = e['fn']()
            ok = (round(v, e['digits']) if e['digits'] is not None else v) == e['value']
            src = 'arithmetic: ' + e['rule']
        else:
            ok, src = True, 'layout of the drawing: ' + e['why']
        if not ok:
            bad += 1
            print('DIFFERS', name, e)
        rows.append((name, e['value'], e['unit'], src, e.get('note', '')))
    if md:
        print('| name | value | unit | source |\n|---|---|---|---|')
        for r in rows:
            print('| `%s` | %s | %s | %s%s |' % (r[0], r[1], r[2], r[3].replace('|', '/'), (' (%s)' % r[4]) if r[4] else ''))
    kinds = {k: sum(1 for e in N.values() if e['kind'] == k) for k in 'JTAL'}
    print('fc7_data: %d numbers (%d from JSON files, %d from texts, %d arithmetic, %d layout of the drawing), %d differ from their source'
          % (len(N), kinds['J'], kinds['T'], kinds['A'], kinds['L'], bad))
    return bad


if __name__ == '__main__':
    if len(sys.argv) < 2:
        sys.exit('usage: python fc7_data.py <folder that holds model2 and model3> [md]')
    sys.exit(1 if check(sys.argv[1], 'md' in sys.argv[2:]) else 0)
