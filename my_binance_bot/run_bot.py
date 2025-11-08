import sys, os
sys.path.append(os.path.join(os.path.dirname(__file__), "src"))  # ✅ Add src folder to path

from basic_bot import BasicBot

if __name__ == "__main__":
    bot = BasicBot()
    print("✅ Bot connected successfully to Binance Testnet")

    try:
        order = bot.place_market_order(symbol="BTCUSDT", side="BUY", quantity=0.001)
        print("Order placed successfully:", order)
    except Exception as e:
        print("⚠️ Error placing order:", e)
