import sys
from datetime import datetime
from typing import Any, Callable, Dict, List

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")


class DictionaryStoreAgent:
    """
    متجر إلكتروني يعتمد على القواميس (Dictionaries) لإدارة:
    - كتالوج البضائع (catalog)
    - سلة المشتريات (cart)
    - سجل الفواتير وحالة المتجر (state)
    """

    def __init__(self, store_name: str = "متجر النخبة") -> None:
        self.state: Dict[str, Any] = {
            "store_name": store_name,
            "currency": "IQD",
            "orders_count": 0,
            "total_sales": 0,
            "orders": [],
        }

        # قاموس البضائع: معرف المنتج -> بياناته (الاسم، السعر، المخزون)
        self.catalog: Dict[str, Dict[str, Any]] = {
            "1": {"name": "سماعة لاسلكية", "price": 45000, "stock": 12},
            "2": {"name": "لوحة مفاتيح ميكانيكية", "price": 85000, "stock": 7},
            "3": {"name": "ماوس ألعاب", "price": 35000, "stock": 15},
            "4": {"name": "شاحن سريع 65W", "price": 25000, "stock": 20},
            "5": {"name": "حقيبة لابتوب", "price": 50000, "stock": 9},
        }

        # قاموس سلة الشراء: معرف المنتج -> الكمية المطلوبة
        self.cart: Dict[str, int] = {}

        # قاموس ربط الأوامر بالدوال
        self.commands: Dict[str, Callable[[str], str]] = {
            "items": self._cmd_list_items,
            "add": self._cmd_add_to_cart,
            "remove": self._cmd_remove_from_cart,
            "cart": self._cmd_show_cart,
            "checkout": self._cmd_checkout,
            "sales": self._cmd_sales_report,
            "help": self._cmd_help,
        }

    def _format_price(self, amount: int | float) -> str:
        return f"{int(round(amount)):,} {self.state['currency']}"

    def _cmd_list_items(self, _: str) -> str:
        lines: List[str] = [f"=== بضائع {self.state['store_name']} ==="]
        for pid, item in self.catalog.items():
            lines.append(
                f"  [{pid}] {item['name']} | السعر: {self._format_price(item['price'])} | المتوفر: {item['stock']}"
            )
        return "\n".join(lines)

    def _cmd_add_to_cart(self, args: str) -> str:
        # الصيغة: add 1 2  (رقم المنتج والكمية)
        parts = args.strip().split()
        if not parts:
            return "اكتب رقم المنتج والكمية. مثال: add 1 2"

        pid = parts[0]
        qty = 1
        if len(parts) > 1:
            if not parts[1].isdigit() or int(parts[1]) <= 0:
                return "الكمية يجب أن تكون رقماً صحيحاً أكبر من صفر."
            qty = int(parts[1])

        item = self.catalog.get(pid)
        if not item:
            return f"لا يوجد منتج بالرقم '{pid}'."

        current_in_cart = self.cart.get(pid, 0)
        if current_in_cart + qty > item["stock"]:
            available = item["stock"] - current_in_cart
            return f"الكمية غير متوفرة. المتبقي للإضافة من '{item['name']}': {available}."

        self.cart[pid] = current_in_cart + qty
        line_total = item["price"] * self.cart[pid]
        return (
            f"تمت إضافة '{item['name']}' (الكمية في السلة: {self.cart[pid]}) | "
            f"مجموع هذا الصنف: {self._format_price(line_total)}"
        )

    def _cmd_remove_from_cart(self, args: str) -> str:
        pid = args.strip()
        if pid not in self.cart:
            return f"المنتج رقم '{pid}' غير موجود في السلة."
        item_name = self.catalog[pid]["name"]
        del self.cart[pid]
        return f"تمت إزالة '{item_name}' من السلة."

    def _calculate_cart_total(self) -> int:
        total = 0
        for pid, qty in self.cart.items():
            total += self.catalog[pid]["price"] * qty
        return total

    def _cmd_show_cart(self, _: str) -> str:
        if not self.cart:
            return "سلة المشتريات فارغة حالياً."

        lines: List[str] = ["=== سلة المشتريات ==="]
        total = 0
        for pid, qty in self.cart.items():
            item = self.catalog[pid]
            subtotal = item["price"] * qty
            total += subtotal
            lines.append(
                f"  - {item['name']} × {qty} ({self._format_price(item['price'])}) = {self._format_price(subtotal)}"
            )
        lines.append("-" * 35)
        lines.append(f"المجموع الكلي للسلة: {self._format_price(total)}")
        return "\n".join(lines)

    def _cmd_checkout(self, _: str) -> str:
        if not self.cart:
            return "لا يمكن إتمام البيع والسلة فارغة."

        total = self._calculate_cart_total()
        purchased_items: List[Dict[str, Any]] = []

        for pid, qty in self.cart.items():
            item = self.catalog[pid]
            if qty > item["stock"]:
                return f"تعذر إتمام الشراء لأن مخزون '{item['name']}' تغير."
            item["stock"] -= qty
            purchased_items.append(
                {
                    "id": pid,
                    "name": item["name"],
                    "qty": qty,
                    "unit_price": item["price"],
                    "subtotal": item["price"] * qty,
                }
            )

        self.state["orders_count"] += 1
        self.state["total_sales"] += total

        order_record: Dict[str, Any] = {
            "order_id": self.state["orders_count"],
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "items": purchased_items,
            "total": total,
        }
        self.state["orders"].append(order_record)
        self.cart.clear()

        return (
            f"تم إتمام البيع بنجاح! رقم الفاتورة: #{order_record['order_id']}\n"
            f"المبلغ المدفوع: {self._format_price(total)}"
        )

    def _cmd_sales_report(self, _: str) -> str:
        return (
            f"عدد الفواتير المكتملة: {self.state['orders_count']} | "
            f"إجمالي المبيعات: {self._format_price(self.state['total_sales'])}"
        )

    def _cmd_help(self, _: str) -> str:
        return (
            "الأوامر المتاحة:\n"
            "  items          -> عرض البضائع والأسعار والمخزون\n"
            "  add 1 2        -> إضافة المنتج رقم 1 بكمية 2 إلى السلة\n"
            "  remove 1       -> حذف المنتج رقم 1 من السلة\n"
            "  cart           -> عرض السلة وحساب المجموع\n"
            "  checkout       -> إتمام عملية البيع وخصم المخزون\n"
            "  sales          -> عرض إجمالي المبيعات والفواتير\n"
            "  exit           -> إنهاء البرنامج"
        )

    def handle_input(self, raw_text: str) -> str:
        text = raw_text.strip()
        if not text:
            return ""
        parts = text.split(maxsplit=1)
        cmd_key = parts[0].lower()
        cmd_args = parts[1] if len(parts) > 1 else ""

        action = self.commands.get(cmd_key)
        if not action:
            return f"أمر غير معروف '{cmd_key}'. اكتب 'help' لعرض الأوامر."
        return action(cmd_args)


def run_store() -> None:
    store = DictionaryStoreAgent(store_name="متجر النخبة")
    print(store._cmd_list_items(""))
    print("\nاكتب 'help' لعرض الأوامر أو 'exit' للخروج.\n")

    while True:
        try:
            user_input = input(">> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nتم إغلاق المتجر.")
            break

        if not user_input:
            continue
        if user_input.lower() in ["exit", "quit", "خروج"]:
            print("شكراً لاستخدامك المتجر.")
            break

        output = store.handle_input(user_input)
        if output:
            print(output)
            print("-" * 45)


if __name__ == "__main__":
    run_store()
