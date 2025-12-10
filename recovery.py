#!/usr/bin/env python3
"""
BIP39 Seed Recovery Tool

Recovers a BIP39 seed phrase when one word is incorrect by systematically
testing all possible word replacements and verifying against a known Ethereum address.

Usage:
    python recovery.py

Requirements:
    - seed.txt: Your incorrect seed phrase
    - address.txt: Your known Ethereum address
    - bip39.txt: BIP39 English wordlist (included)
"""

import sys
import os
from mnemonic import Mnemonic
from seed_to_eth_addr import seed_to_eth_addr


def load_file(filename, description):
    """
    Load and validate a required input file.
    
    Args:
        filename (str): Path to the file to load
        description (str): Human-readable description for error messages
    
    Returns:
        str: Stripped content of the file
    
    Raises:
        SystemExit: If file doesn't exist, is empty, or cannot be read
    """
    if not os.path.exists(filename):
        print(f"❌ Error: {filename} not found!")
        print(f"   Please create {filename} with your {description}")
        sys.exit(1)
    
    try:
        with open(filename, "r", encoding="utf-8") as f:
            content = f.read().strip()
        
        if not content:
            print(f"❌ Error: {filename} is empty!")
            print(f"   Please add your {description} to this file")
            sys.exit(1)
        
        return content
    except Exception as e:
        print(f"❌ Error reading {filename}: {e}")
        sys.exit(1)


def main():
    """
    Main recovery function.
    
    Systematically tests all possible single-word replacements in a BIP39 seed phrase
    to find the correct seed that matches a known Ethereum address.
    """
    print("=" * 70)
    print("BIP39 Seed Recovery Tool")
    print("=" * 70)
    print()
    
    # Initialize BIP39 checker
    mnemo = Mnemonic("english")
    
    # Load BIP39 wordlist
    print("Loading BIP39 wordlist...")
    wordlist_content = load_file("bip39.txt", "BIP39 English wordlist")
    WORDLIST = [line.strip() for line in wordlist_content.split('\n') if line.strip()]
    print(f"✓ Loaded {len(WORDLIST)} BIP39 words\n")
    
    # Load seed phrase
    print("Loading seed phrase...")
    seed_phrase = load_file("seed.txt", "incorrect seed phrase")
    
    # Load target address for verification
    print("Loading target address...")
    target_address = load_file("address.txt", "Ethereum address")
    target_address = target_address.lower()
    
    # Validate address format
    if not target_address.startswith("0x") or len(target_address) != 42:
        print("⚠️  Warning: Address format looks unusual (should be 0x... with 42 characters)")
        print(f"   Address: {target_address}")
        response = input("   Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)
    
    print()
    print("-" * 70)
    
    # Normalize and split
    words = seed_phrase.lower().split()
    if not words:
        print("❌ Error: seed.txt appears to be empty after parsing")
        sys.exit(1)
    
    # Validate seed length
    if len(words) not in [12, 15, 18, 21, 24]:
        print(f"⚠️  Warning: Unusual seed length ({len(words)} words)")
        print("   Standard BIP39 seeds are 12, 15, 18, 21, or 24 words")
        print("   Most wallets use 12 or 24 words")
        response = input("   Continue anyway? (y/n): ")
        if response.lower() != 'y':
            sys.exit(0)
        print()
    
    # Validate all original words are in BIP39 list
    missing_words = [w for w in words if w not in WORDLIST]
    if missing_words:
        print(f"❌ Error: These words are not in the BIP39 wordlist:")
        for word in missing_words:
            print(f"   - {word}")
        print("\n   Please check for typos or use valid BIP39 words")
        sys.exit(1)
    
    print(f"Original seed ({len(words)} words): {seed_phrase}")
    print(f"Target address: {target_address}")
    print()
    print("Searching for valid checksum variants by replacing one word at a time...")
    print("This will test up to {:,} combinations".format(len(words) * len(WORDLIST)))
    print()
    
    found = False
    total_checked = 0
    
    # Try replacing each word with every possible word in the dictionary
    for pos in range(len(words)):
        original_word = words[pos]
        print(f"Testing position {pos+1}/{len(words)} (original word: '{original_word}')...", end='\r')
        
        for candidate in WORDLIST:
            if candidate == original_word:
                continue  # Skip the original
            
            total_checked += 1
            
            # Create new phrase
            test_words = words.copy()
            test_words[pos] = candidate
            test_phrase = " ".join(test_words)
            
            # Check if it's a valid BIP39 mnemonic
            if mnemo.check(test_phrase):
                # Derive Ethereum address to confirm
                try:
                    address = seed_to_eth_addr(test_phrase)
                    address_lower = address.lower()
                    
                    # Only log when it matches
                    if address_lower == target_address:
                        print(" " * 80, end='\r')  # Clear the progress line
                        print("=" * 70)
                        print("✓ MATCH FOUND!")
                        print("=" * 70)
                        print(f"Position {pos+1}: '{original_word}' → '{candidate}'")
                        print(f"Recovered seed: {test_phrase}")
                        print(f"ETH Address: {address}")
                        print()
                        print("⚠️  IMPORTANT: Write down your recovered seed and store it securely!")
                        print("⚠️  Delete seed.txt and address.txt after recovery!")
                        print("=" * 70)
                        found = True
                        break  # Exit inner loop
                except Exception:
                    continue  # Should not happen if mnemo.check passed, but safe
        
        if found:
            break  # Exit outer loop
    
    print(" " * 80, end='\r')  # Clear the progress line
    
    if not found:
        print("\n" + "=" * 70)
        print("❌ No match found")
        print("=" * 70)
        print(f"Tested {total_checked:,} combinations with no match.")
        print()
        print("Possible reasons:")
        print("  • More than one word is incorrect")
        print("  • The address is from a different derivation path")
        print("  • The address is not from this seed")
        print("  • The word order is incorrect")
        print("=" * 70)
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Recovery interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)