"""
Sydney Metro West – Project Controls Integration
BUSM 7710 | Western Sydney University | 2026
Generates: EVM analysis, KPI dashboard, risk matrix, schedule chart
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
import warnings
warnings.filterwarnings('ignore')

# ─────────────────────────────────────────────
# 1. EARNED VALUE DATA
# ─────────────────────────────────────────────
months = list(range(1, 19))
bac = 12500  # $M

pv_cumulative = [208, 417, 625, 833, 1042, 1250, 1563, 1875, 2188,
                 2500, 2708, 2917, 3125, 3333, 3542, 3646, 3698, 3750]
ev_cumulative = [190, 380, 570, 750, 938, 1125, 1350, 1575, 1800,
                 2025, 2194, 2363, 2531, 2700, 2869, 2970, 3172, 3375]
ac_cumulative = [200, 405, 615, 825, 1035, 1250, 1470, 1710, 1950,
                 2200, 2380, 2560, 2740, 2920, 3100, 3230, 3415, 3600]

df = pd.DataFrame({
    'Month': months,
    'PV': pv_cumulative,
    'EV': ev_cumulative,
    'AC': ac_cumulative
})
df['CV']  = df['EV'] - df['AC']
df['SV']  = df['EV'] - df['PV']
df['CPI'] = (df['EV'] / df['AC']).round(3)
df['SPI'] = (df['EV'] / df['PV']).round(3)
df['EAC'] = (bac / df['CPI']).round(1)
df['VAC'] = (bac - df['EAC']).round(1)

print("=" * 60)
print("  SYDNEY METRO WEST – EVM REPORT (Month 18)")
print("=" * 60)
latest = df.iloc[-1]
print(f"  BAC  : ${bac:,}M")
print(f"  PV   : ${latest['PV']:,.0f}M")
print(f"  EV   : ${latest['EV']:,.0f}M")
print(f"  AC   : ${latest['AC']:,.0f}M")
print(f"  CV   : ${latest['CV']:,.0f}M  {'⚠ OVER BUDGET' if latest['CV']<0 else '✓'}")
print(f"  SV   : ${latest['SV']:,.0f}M  {'⚠ BEHIND SCHEDULE' if latest['SV']<0 else '✓'}")
print(f"  CPI  : {latest['CPI']}")
print(f"  SPI  : {latest['SPI']}")
print(f"  EAC  : ${latest['EAC']:,.0f}M")
print(f"  VAC  : ${latest['VAC']:,.0f}M")
print("=" * 60)

# ─────────────────────────────────────────────
# 2. RISK REGISTER
# ─────────────────────────────────────────────
risks = pd.DataFrame({
    'ID':          ['R01','R02','R03','R04','R05','R06','R07','R08','R09','R10','R11','R12'],
    'Description': ['TBM breakdown','Unexpected ground conditions','Utility conflicts',
                    'Material cost escalation','Approval delays','Labour shortages',
                    'Scope creep','Interface failures','Community opposition',
                    'Currency fluctuation','Pandemic disruption','Signalling failures'],
    'Probability': [4,3,4,3,3,3,4,3,2,2,2,3],
    'Impact':      [4,4,3,4,4,3,3,4,3,3,4,4],
    'Response':    ['Mitigate','Mitigate','Avoid','Transfer','Mitigate','Mitigate',
                    'Avoid','Mitigate','Accept','Transfer','Accept','Mitigate']
})
risks['Score'] = risks['Probability'] * risks['Impact']
risks['Level'] = risks['Score'].apply(
    lambda s: 'Critical' if s>=16 else ('High' if s>=10 else ('Medium' if s>=5 else 'Low')))

# ─────────────────────────────────────────────
# 3. MILESTONES
# ─────────────────────────────────────────────
milestones = pd.DataFrame({
    'Milestone': ['Charter Approved','EIA Approval','Contractor Procurement',
                  'TBM Launch West','TBM Launch East','50% Tunnel Drive',
                  'Tunnel Breakthrough','Station Works Complete',
                  'Systems Installation','SIT Complete','Trial Ops','Revenue Service'],
    'Planned_Month': [2,6,9,13,15,24,30,36,42,48,51,60],
    'Forecast_Month':[2,7,9,13,16,26,33,39,42,48,51,63],
    'Status': ['Complete','Complete','Complete','Complete','Complete','Complete',
               'At Risk','At Risk','Not Started','Not Started','Not Started','At Risk']
})
milestones['Delay'] = milestones['Forecast_Month'] - milestones['Planned_Month']

# ─────────────────────────────────────────────
# 4. DASHBOARD PLOT
# ─────────────────────────────────────────────
fig = plt.figure(figsize=(20, 24))
fig.patch.set_facecolor('#0f1117')
gs = GridSpec(4, 2, figure=fig, hspace=0.45, wspace=0.35)

DARK = '#0f1117'; CARD = '#1e2130'; TEXT = '#e0e0e0'
GREEN = '#00d084'; RED = '#ff4d6d'; AMBER = '#ffd166'; BLUE = '#4cc9f0'; PURPLE = '#7b2fff'

def card_bg(ax):
    ax.set_facecolor(CARD)
    for spine in ax.spines.values():
        spine.set_edgecolor('#2a2d3e')

# — Panel 1: EVM S-Curves —
ax1 = fig.add_subplot(gs[0, :])
card_bg(ax1)
ax1.plot(df['Month'], df['PV'], color=BLUE,   lw=2.5, label='Planned Value (PV)', marker='o', ms=4)
ax1.plot(df['Month'], df['EV'], color=GREEN,  lw=2.5, label='Earned Value (EV)',  marker='s', ms=4)
ax1.plot(df['Month'], df['AC'], color=RED,    lw=2.5, label='Actual Cost (AC)',   marker='^', ms=4)
ax1.fill_between(df['Month'], df['EV'], df['AC'], alpha=0.15, color=RED,  label='Cost Overrun')
ax1.fill_between(df['Month'], df['EV'], df['PV'], alpha=0.15, color=AMBER,label='Schedule Gap')
ax1.axvline(18, color='white', lw=1, ls='--', alpha=0.5)
ax1.text(18.3, 200, 'Now (M18)', color='white', fontsize=9, alpha=0.7)
ax1.set_title('EVM S-Curves — Sydney Metro West', color=TEXT, fontsize=14, fontweight='bold', pad=10)
ax1.set_xlabel('Month', color=TEXT); ax1.set_ylabel('Cumulative Cost ($M AUD)', color=TEXT)
ax1.tick_params(colors=TEXT); ax1.legend(facecolor=CARD, labelcolor=TEXT, fontsize=9)
ax1.yaxis.set_major_formatter(plt.FuncFormatter(lambda x,_: f'${x:,.0f}M'))

# — Panel 2: CPI & SPI Trend —
ax2 = fig.add_subplot(gs[1, 0])
card_bg(ax2)
ax2.plot(df['Month'], df['CPI'], color=GREEN, lw=2.5, label='CPI', marker='o', ms=4)
ax2.plot(df['Month'], df['SPI'], color=BLUE,  lw=2.5, label='SPI', marker='s', ms=4)
ax2.axhline(1.0, color='white', lw=1.5, ls='--', alpha=0.6, label='Target = 1.0')
ax2.fill_between(df['Month'], df['CPI'], 1, where=(df['CPI']<1), alpha=0.2, color=RED)
ax2.fill_between(df['Month'], df['SPI'], 1, where=(df['SPI']<1), alpha=0.2, color=AMBER)
ax2.set_title('CPI & SPI Performance Trend', color=TEXT, fontsize=12, fontweight='bold')
ax2.set_xlabel('Month', color=TEXT); ax2.set_ylabel('Index', color=TEXT)
ax2.tick_params(colors=TEXT); ax2.legend(facecolor=CARD, labelcolor=TEXT, fontsize=9)
ax2.set_ylim(0.75, 1.15)

# — Panel 3: EAC vs BAC —
ax3 = fig.add_subplot(gs[1, 1])
card_bg(ax3)
ax3.plot(df['Month'], df['EAC'], color=RED,  lw=2.5, label='EAC (Forecast)', marker='o', ms=4)
ax3.axhline(bac, color=GREEN, lw=2, ls='--', label=f'BAC = ${bac:,}M')
ax3.fill_between(df['Month'], df['EAC'], bac, where=(df['EAC']>bac), alpha=0.2, color=RED)
ax3.set_title('Estimate at Completion vs BAC', color=TEXT, fontsize=12, fontweight='bold')
ax3.set_xlabel('Month', color=TEXT); ax3.set_ylabel('$M AUD', color=TEXT)
ax3.tick_params(colors=TEXT); ax3.legend(facecolor=CARD, labelcolor=TEXT, fontsize=9)
ax3.yaxis.set_major_formatter(plt.FuncFormatter(lambda x,_: f'${x:,.0f}M'))

# — Panel 4: Risk Matrix —
ax4 = fig.add_subplot(gs[2, 0])
card_bg(ax4)
colours = {'Critical':'#ff4d6d','High':'#ff9f43','Medium':'#ffd166','Low':'#00d084'}
for _, r in risks.iterrows():
    c = colours[r['Level']]
    ax4.scatter(r['Probability'], r['Impact'], color=c, s=200, zorder=5, edgecolors='white', lw=0.5)
    ax4.annotate(r['ID'], (r['Probability'], r['Impact']),
                 textcoords='offset points', xytext=(6,4), color=TEXT, fontsize=7)
for lvl, col in colours.items():
    ax4.scatter([], [], color=col, label=lvl, s=80)
ax4.set_xlim(0.5, 5.5); ax4.set_ylim(0.5, 5.5)
ax4.set_xticks([1,2,3,4,5]); ax4.set_yticks([1,2,3,4,5])
ax4.set_xlabel('Probability', color=TEXT); ax4.set_ylabel('Impact', color=TEXT)
ax4.set_title('Risk Matrix', color=TEXT, fontsize=12, fontweight='bold')
ax4.tick_params(colors=TEXT); ax4.legend(facecolor=CARD, labelcolor=TEXT, fontsize=8)
ax4.grid(True, alpha=0.1, color='white')

# — Panel 5: Milestone Tracker —
ax5 = fig.add_subplot(gs[2, 1])
card_bg(ax5)
status_colours = {'Complete':GREEN, 'At Risk':RED, 'Not Started':BLUE}
y_pos = range(len(milestones))
for i, (_, m) in enumerate(milestones.iterrows()):
    col = status_colours[m['Status']]
    ax5.barh(i, m['Planned_Month'],  color='#2a2d3e', height=0.4)
    ax5.barh(i, m['Forecast_Month'], color=col, alpha=0.7, height=0.4)
    ax5.text(m['Forecast_Month']+0.5, i, f"+{m['Delay']}m" if m['Delay']>0 else '✓',
             va='center', color=TEXT, fontsize=7)
ax5.set_yticks(list(y_pos))
ax5.set_yticklabels(milestones['Milestone'], color=TEXT, fontsize=7)
ax5.set_xlabel('Month', color=TEXT); ax5.tick_params(colors=TEXT)
ax5.set_title('Milestone Tracker', color=TEXT, fontsize=12, fontweight='bold')
patches = [mpatches.Patch(color=c, label=l) for l, c in status_colours.items()]
ax5.legend(handles=patches, facecolor=CARD, labelcolor=TEXT, fontsize=8)

# — Panel 6: KPI Gauges —
ax6 = fig.add_subplot(gs[3, :])
card_bg(ax6)
kpis = [('CPI', 0.94, 1.0), ('SPI', 0.90, 1.0), ('% Complete', 27, 30),
        ('Risk Closeout %', 52, 60), ('Stakeholder Sat.', 3.8, 4.0), ('Safety TRIFR', 4.2, 5.0)]
x_pos = np.linspace(0.08, 0.92, len(kpis))
for i, (name, actual, target) in enumerate(kpis):
    pct = min(actual / target, 1.2)
    colour = GREEN if pct >= 1.0 else (AMBER if pct >= 0.9 else RED)
    ax6.add_patch(plt.Circle((x_pos[i], 0.5), 0.09, color='#2a2d3e', transform=ax6.transAxes, zorder=2))
    wedge_deg = min(pct, 1.0) * 360
    from matplotlib.patches import Wedge
    w = Wedge((x_pos[i], 0.5), 0.09, 90, 90 - wedge_deg,
              transform=ax6.transAxes, facecolor=colour, alpha=0.85, zorder=3)
    ax6.add_patch(w)
    ax6.text(x_pos[i], 0.5, f'{actual}', ha='center', va='center',
             color=TEXT, fontsize=11, fontweight='bold', transform=ax6.transAxes, zorder=4)
    ax6.text(x_pos[i], 0.12, name, ha='center', color=TEXT, fontsize=9, transform=ax6.transAxes)
    ax6.text(x_pos[i], 0.85, f'Target: {target}', ha='center', color=AMBER, fontsize=8, transform=ax6.transAxes)
ax6.set_xlim(0,1); ax6.set_ylim(0,1)
ax6.axis('off')
ax6.set_title('Executive KPI Dashboard', color=TEXT, fontsize=12, fontweight='bold', y=0.98)

fig.suptitle('Sydney Metro West — Project Controls Dashboard\nBUSM 7710 | Western Sydney University | 2026',
             color=TEXT, fontsize=16, fontweight='bold', y=0.995)

plt.savefig('sydney_metro_west_dashboard.png', dpi=150, bbox_inches='tight',
            facecolor=DARK, edgecolor='none')
plt.close()
print("\n✓ Dashboard saved: sydney_metro_west_dashboard.png")
