"""
Analyze what the expected transaction should be based on current balances
"""

PERSON1_ADDRESS = "0x10676787c11211e03EB5a93AddaA1c10F16762F9"
PERSON2_ADDRESS = "0x84f7Aa990C0B89D8AA4216CC39A69Fc4E493fBFE"

# Current balances (from previous check)
P1_BALANCE_ETH = 0.724005710
P2_BALANCE_ETH = 0.050000000
TOTAL_ETH = 0.774005710

print("=" * 70)
print("EXPECTED TRANSACTION ANALYSIS")
print("=" * 70)
print(f"\nCurrent Balances:")
print(f"  Person 1: {P1_BALANCE_ETH:.9f} ETH")
print(f"  Person 2: {P2_BALANCE_ETH:.9f} ETH")
print(f"  Total:    {TOTAL_ETH:.9f} ETH")
print(f"\nCurrent Distribution:")
print(f"  Person 1: {(P1_BALANCE_ETH/TOTAL_ETH)*100:.2f}%")
print(f"  Person 2: {(P2_BALANCE_ETH/TOTAL_ETH)*100:.2f}%")

print("\n" + "=" * 70)
print("\nExample Split Scenarios:")
print("=" * 70)

# Common split percentages
splits = [
    (50, 50),   # 50/50
    (60, 40),   # 60/40
    (70, 30),   # 70/30
    (80, 20),   # 80/20
]

for p1_pct, p2_pct in splits:
    p1_target = (TOTAL_ETH * p1_pct) / 100
    p2_target = (TOTAL_ETH * p2_pct) / 100
    
    p1_diff = p1_target - P1_BALANCE_ETH
    p2_diff = p2_target - P2_BALANCE_ETH
    
    print(f"\n{p1_pct}% / {p2_pct}% Split:")
    print(f"  Person 1 target: {p1_target:.9f} ETH (current: {P1_BALANCE_ETH:.9f} ETH)")
    print(f"  Person 2 target: {p2_target:.9f} ETH (current: {P2_BALANCE_ETH:.9f} ETH)")
    
    if p1_diff < 0:
        print(f"  -> Person 1 needs to PAY {abs(p1_diff):.9f} ETH to Person 2")
    elif p2_diff < 0:
        print(f"  -> Person 2 needs to PAY {abs(p2_diff):.9f} ETH to Person 1")
    else:
        print(f"  -> No payment needed (balances already match)")

print("\n" + "=" * 70)
print("\nCONCLUSION:")
print("=" * 70)
print("\nSince Person 1 has 93.5% and Person 2 has 6.5% of the total,")
print("for ANY split where Person 2 gets more than 6.5%, Person 1")
print("would need to pay Person 2.")
print("\nFor a 50/50 split, Person 1 would pay ~0.337 ETH to Person 2")
print("For a 60/40 split, Person 1 would pay ~0.289 ETH to Person 2")
print("\n" + "=" * 70)
