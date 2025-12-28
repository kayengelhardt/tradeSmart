#!/usr/bin/env python3
"""
Simple test for TradeSmart PowerX Strategy
Tests with a single stock to avoid rate limits
"""

from ts import PowerXStrategy

# Initialize with your API key
API_KEY = '4UDV1T91NJYW6MUP'

print("="*60)
print("TradeSmart PowerX Strategy - Simple Test")
print("="*60)
print("\nTesting with AAPL (Apple Inc.)")
print("This will make 5 API calls with rate limiting...")
print("="*60 + "\n")

strategy = PowerXStrategy(API_KEY, rate_limit_delay=12)

# Test LONG signal
print("Checking for LONG signal...\n")
long_signal = strategy.check_powerx_long_signal('AAPL')

print("\n" + "="*60)
print("LONG Signal Results")
print("="*60)

if long_signal.get('error'):
    print(f"Error: {long_signal['error']}")
elif long_signal['signal']:
    print("✓ LONG SIGNAL FOUND!")
    print(f"  Symbol: {long_signal['symbol']}")
    print(f"  Price: ${long_signal['price']:.2f}")
    print(f"  RSI: {long_signal['rsi']:.2f} {'✓' if long_signal['rsi_condition'] else '✗'}")
    print(f"  MACD: {long_signal['macd']:.4f} vs Signal: {long_signal['macd_signal']:.4f} {'✓' if long_signal['macd_condition'] else '✗'}")
    print(f"  Price vs SMA(20): ${long_signal['price']:.2f} vs ${long_signal['sma_20']:.2f} {'✓' if long_signal['trend_condition'] else '✗'}")
    print(f"  Timestamp: {long_signal['timestamp']}")
else:
    print("✗ No LONG signal found")
    print(f"  Symbol: {long_signal['symbol']}")
    print(f"  Price: ${long_signal['price']:.2f}")
    print(f"  RSI: {long_signal['rsi']:.2f} {'✓' if long_signal['rsi_condition'] else '✗'} (need 50-70)")
    print(f"  MACD: {long_signal['macd']:.4f} vs Signal: {long_signal['macd_signal']:.4f} {'✓' if long_signal['macd_condition'] else '✗'} (need MACD > Signal)")
    print(f"  Price vs SMA(20): ${long_signal['price']:.2f} vs ${long_signal['sma_20']:.2f} {'✓' if long_signal['trend_condition'] else '✗'} (need Price > SMA)")

print("\n" + "="*60)
print("Test Complete!")
print("="*60)
