import csv
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

STOCK_FILE = os.path.join(BASE_DIR, "constituents.csv")
OUTPUT_FILE = os.path.join(BASE_DIR, "portfolio_summary.csv")

def load_stocks():
    stocks = {}
    try:
        with open(STOCK_FILE, "r", encoding="utf-8-sig") as file:
            reader = csv.DictReader(file)

            if not reader.fieldnames or "Symbol" not in reader.fieldnames:
                print("Error: Invalid stock CSV format.")
                return stocks
            
            for row in reader:
                symbol = row["Symbol"].strip().upper()
                stocks[symbol] = row.get("Security", "Unknown Company")
        print(f"\nSuccessfully loaded {len(stocks)} stock symbols.")

    except FileNotFoundError:
        print("\nWarning: Stock dataset not found.")
        print("Ticker validation will be unavailable.")

    except OSError as error:
        print(f"\nError loading stock dataset: {error}")
    return stocks

def get_positive_float(message):
    while True:
        try:
            value = float(input(message))
            if value <= 0:
                print("Please enter a value greater than zero.")
                continue
            return value

        except ValueError:
            print("Invalid input! Please enter a numeric value.")


def get_positive_integer(message):
    while True:
        try:
            value = int(input(message))
            if value <= 0:
                print("Quantity must be greater than zero.")
                continue
            return value

        except ValueError:
            print("Please enter a valid whole number.")

def add_stock(portfolio, stocks):
    print("\n========== ADD STOCK ==========")
    symbol = input("Enter stock ticker symbol: ").strip().upper()

    if not symbol:
        print("Ticker symbol cannot be empty.")
        return

    if stocks and symbol not in stocks:
        print(f"\n'{symbol}' was not found in the S&P 500 dataset.")
        choice = input("Add it anyway? (yes/no): ").strip().lower()

        if choice not in ("yes", "y"):
            print("Stock not added.")
            return

    company = stocks.get(symbol, "Unknown Company")
    buy_price = get_positive_float("Enter purchase price per share: ")
    quantity = get_positive_integer("Enter number of shares: ")
    current_price = get_positive_float("Enter current market price: ")
    invested = buy_price * quantity

    print(f"\nCompany: {company}")
    print(f"Investment amount: ${invested:,.2f}")

    if symbol in portfolio:
        existing = portfolio[symbol]
        old_quantity = existing["quantity"]
        new_quantity = old_quantity + quantity
        total_cost = (
            existing["buy_price"] * old_quantity
            + invested
        )
        average_buy_price = total_cost / new_quantity
        existing["buy_price"] = average_buy_price
        existing["quantity"] = new_quantity
        existing["current_price"] = current_price

    else:
        portfolio[symbol] = {
            "company": company,
            "buy_price": buy_price,
            "quantity": quantity,
            "current_price": current_price
        }
    print("\nStock successfully added to your portfolio!")

def calculate_stock_performance(stock):
    buy_price = stock["buy_price"]
    current_price = stock["current_price"]
    quantity = stock["quantity"]
    invested = buy_price * quantity
    market_value = current_price * quantity
    profit_loss = market_value - invested
    percentage = (profit_loss / invested) * 100

    return {
        "invested": invested,
        "market_value": market_value,
        "profit_loss": profit_loss,
        "percentage": percentage
    }

def display_portfolio(portfolio):
    if not portfolio:
        print("\nYour portfolio is empty.")
        return
    print("\n" + "=" * 105)
    print("                      INVESTMENT PORTFOLIO")
    print("=" * 105)
    print(
        f"{'TICKER':<10}"
        f"{'QUANTITY':<12}"
        f"{'BUY PRICE':<15}"
        f"{'CURRENT PRICE':<17}"
        f"{'INVESTED':<15}"
        f"{'VALUE':<15}"
        f"{'RETURN %':<12}"
    )
    print("-" * 105)
    total_invested = 0
    total_market_value = 0

    for symbol, stock in portfolio.items():
        result = calculate_stock_performance(stock)
        total_invested += result["invested"]
        total_market_value += result["market_value"]
        print(
            f"{symbol:<10}"
            f"{stock['quantity']:<12}"
            f"${stock['buy_price']:<14,.2f}"
            f"${stock['current_price']:<16,.2f}"
            f"${result['invested']:<14,.2f}"
            f"${result['market_value']:<14,.2f}"
            f"{result['percentage']:>9.2f}%"
        )

    total_profit_loss = total_market_value - total_invested
    total_percentage = (
        (total_profit_loss / total_invested) * 100
        if total_invested else 0
    )

    print("-" * 105)
    print(f"\nTotal Invested Capital : ${total_invested:,.2f}")
    print(f"Current Portfolio Value: ${total_market_value:,.2f}")
    print(f"Total Profit/Loss      : ${total_profit_loss:,.2f}")
    print(f"Overall Return         : {total_percentage:.2f}%")

    if total_profit_loss > 0:
        print("\nPortfolio Status: PROFIT")

    elif total_profit_loss < 0:
        print("\nPortfolio Status: LOSS")

    else:
        print("\nPortfolio Status: BREAK EVEN")

def export_to_csv(portfolio):
    if not portfolio:
        print("\nNo portfolio data available to export.")
        return

    file_exists = os.path.exists(OUTPUT_FILE)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    total_invested = 0
    total_market_value = 0

    try:
        with open(
            OUTPUT_FILE,
            "a",
            newline="",
            encoding="utf-8"
        ) as file:
            fieldnames = [
                "Timestamp",
                "Ticker",
                "Company",
                "Quantity",
                "Buy Price",
                "Current Price",
                "Invested Amount",
                "Market Value",
                "Profit/Loss",
                "Return Percentage"
            ]

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            if not file_exists or os.path.getsize(OUTPUT_FILE) == 0:
                writer.writeheader()

            for symbol, stock in portfolio.items():
                result = calculate_stock_performance(stock)
                total_invested += result["invested"]
                total_market_value += result["market_value"]
                writer.writerow({
                    "Timestamp": timestamp,
                    "Ticker": symbol,
                    "Company": stock["company"],
                    "Quantity": stock["quantity"],
                    "Buy Price": round(stock["buy_price"], 2),
                    "Current Price": round(stock["current_price"], 2),
                    "Invested Amount": round(result["invested"], 2),
                    "Market Value": round(result["market_value"], 2),
                    "Profit/Loss": round(result["profit_loss"], 2),
                    "Return Percentage": round(result["percentage"], 2)
                })

        print(f"\nPortfolio successfully exported!")
        print(f"File location: {OUTPUT_FILE}")
        print(f"Total Invested: ${total_invested:,.2f}")
        print(f"Market Value: ${total_market_value:,.2f}")

    except OSError as error:
        print(f"\nError exporting portfolio: {error}")

def main():
    portfolio = {}
    stocks = load_stocks()

    while True:
        print("\n" + "=" * 45)
        print("       INVESTMENT PORTFOLIO TRACKER")
        print("=" * 45)
        print("\n1. Add Stock")
        print("2. View Portfolio")
        print("3. Export Portfolio to CSV")
        print("4. Exit")

        choice = input("\nEnter your choice (1-4): ").strip()

        if choice == "1":
            add_stock(portfolio, stocks)

        elif choice == "2":
            display_portfolio(portfolio)

        elif choice == "3":
            export_to_csv(portfolio)

        elif choice == "4":
            print("\nThank you for using Portfolio Tracker!")
            break

        else:
            print("\nInvalid choice! Please select 1, 2, 3, or 4.")

if __name__ == "__main__":
    main()
