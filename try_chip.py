from instruments import FakeChip

chip = FakeChip("W01-C01")
print("Chip:", chip.chip_id)
print("Secret v_pi:", round(chip.v_pi, 3), "V")

for v in [0, 1, 2, 3, 4, 5, 6, 8]:
    p = chip.output_power(v)
    print(f"V = {v} V -> P = {p: 6f} W")