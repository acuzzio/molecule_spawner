head_groups = {
    "Anionic": [
        ("Sulfate", "*OS(=O)(=O)[O-]"),
        ("Sulfonate", "*S(=O)(=O)[O-]"),
        ("Carboxylate", "O=C([O-])*"),
        ("Phosphate", "*OP(=O)(O)[O-]"),
        ("Phosphonate", "*CP(=O)(O)[O-]"),
    ],
    "Cationic": [
        ("Quaternary ammonium", "*[N+](C)(C)C"),
        ("Protonated amine", "*[NH3+]"),
        ("Imidazolium (simplified)", "[n+]1(C)ccn(c1)*"),
        ("Pyridinium (simplified)", "[n+]1(ccccc1)*"),
    ],
    "Nonionic": [
        ("PEG (short motif)", "*OCCO"),
        ("Alkyl glucoside", "*OC1C(O)C(O)C(O)C(O)C1O"),
        ("Amine oxide", "*[N+](C)(C)[O-]"),
        ("Amide", "*C(=O)N"),
    ],
    "Zwitterionic": [
        ("Betaine", "*[N+](C)(C)CC(=O)[O-]"),
        ("Sulfobetaine", "*[N+](C)(C)CCS(=O)(=O)[O-]"),
        ("Phosphocholine", "*OP(=O)([O-])OCC[N+](C)(C)C"),
    ],
}

tails = {
    "C12": "CCCCCCCCCCCC",
    "C14": "CCCCCCCCCCCCCC",
}
