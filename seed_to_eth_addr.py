#!/usr/bin/env python3
"""
Ethereum Address Derivation from BIP39 Seed Phrase
"""

from eth_account import Account


def seed_to_eth_addr(mnemonic: str, passphrase: str = "") -> str:
    """
    Converts a BIP39 mnemonic seed phrase (12 or 24 words) into the default Ethereum address.
    This uses the standard derivation path m/44'/60'/0'/0/0 and is fully compatible with:
    - Trust Wallet (12-word seeds)
    - Ledger Stax / Ledger Live (12-word or 24-word seeds)
    
    No extra passphrase is used by default (most wallets leave it empty).
    
    Args:
        mnemonic (str): Space-separated seed phrase, e.g. "become useless welcome width rubber useless video long chunk bacon inform dilemma"
        passphrase (str, optional): BIP39 passphrase (leave empty "" for Trust Wallet / Ledger default)
    
    Returns:
        str: Checksummed Ethereum address (0x...)
    
    Raises:
        ValueError: If the mnemonic is invalid (wrong words, checksum fail, or wrong length)
    """
    # Enable HD wallet features (this is a standard warning in eth-account, safe to use)
    Account.enable_unaudited_hdwallet_features()
    
    try:
        # Derives the first address using the exact same logic as Trust Wallet and Ledger
        acct = Account.from_mnemonic(mnemonic, passphrase=passphrase)
        return acct.address
    except Exception as e:
        raise ValueError(f"Invalid mnemonic phrase: {e}")
