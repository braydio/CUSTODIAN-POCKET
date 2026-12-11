# Final retry failure excerpts

- CE2B: after Bastion armor, weight and heavy interruption passed, bastion() asserted e->wind==14.
- RC1: ui_test() asserted !menu_audio_choice.
- Courier: controls() asserted menu_choice==8.
- RC19: occupation, supply conversion, construction exclusion, melee/ranged damage, cover, destruction and production shutdown passed; counter() asserted raid_active&&operation_sector==j&&operation_origin==origin&&reserves[origin]==6.
- RC20: sector stock, power, recipe rates, blocked/starved/blackout and route cargo/readiness cases passed; check() asserted command_tab==0.
- RC3 campaign: main() asserted auto_nights==3&&!raid_active&&state_sane().
- Legacy acceptance: bounded 32-second process timeout; no passing receipt.
- Earlier raw persistence and presentation assertions remain failed, even though targeted current-contract probes passed. Two historical migration dependencies are still unavailable.
