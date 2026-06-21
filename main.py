from abc import ABC, abstractmethod


class BaseAccount(ABC):
    bank_name = "Vietcombank"

    def __init__(self, account_number, owner_name, balance=0):
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")

        self.account_number = account_number
        self.owner_name = owner_name
        self.__balance = balance

    @property
    def owner_name(self):
        return self.__owner_name

    @owner_name.setter
    def owner_name(self, value):
        self.__owner_name = " ".join(value.strip().upper().split())

    @property
    def balance(self):
        return self.__balance

    def _change_balance(self, amount):
        self.__balance += amount

    @abstractmethod
    def deposit(self, amount):
        pass

    @abstractmethod
    def withdraw(self, amount):
        pass

    def __add__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented

        return self.balance + other.balance

    def __lt__(self, other):
        if not isinstance(other, BaseAccount):
            return NotImplemented

        return self.balance < other.balance

    @staticmethod
    def validate_account_number(account_number):
        return account_number.isdigit() and len(account_number) == 10

    @classmethod
    def update_bank_name(cls, new_name):
        BaseAccount.bank_name = new_name

    def show_basic_info(self):
        print(f"Ngân hàng: {self.bank_name}")
        print(f"Số tài khoản: {self.account_number}")
        print(f"Chủ tài khoản: {self.owner_name}")
        print(f"Số dư: {self.balance:,.0f} VND")


class SavingsAccount(BaseAccount):
    def __init__(self, account_number, owner_name, interest_rate, balance=0):
        super().__init__(account_number, owner_name, balance)
        self.interest_rate = interest_rate

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")

        self._change_balance(amount)
        return amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")

        penalty_fee = amount * 0.02
        total_amount = amount + penalty_fee

        if total_amount > self.balance:
            raise ValueError("Số dư không đủ để rút tiền và trả phí.")

        self._change_balance(-total_amount)

        return penalty_fee

    def apply_interest(self):
        interest_money = self.balance * self.interest_rate
        self._change_balance(interest_money)

        return interest_money


class CreditAccount(BaseAccount):
    def __init__(self, account_number, owner_name, credit_limit, balance=0):
        super().__init__(account_number, owner_name, balance)
        self.credit_limit = credit_limit

    def deposit(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền nạp phải lớn hơn 0.")

        self._change_balance(amount)
        return amount

    def withdraw(self, amount):
        if amount <= 0:
            raise ValueError("Số tiền rút phải lớn hơn 0.")

        if self.balance - amount < -self.credit_limit:
            raise ValueError("Vượt quá hạn mức thấu chi cho phép.")

        self._change_balance(-amount)
        return amount


class DigitalPremiumMixin:
    def cashback_reward(self, amount):
        if amount > 5_000_000:
            cashback = amount * 0.01
            self._change_balance(cashback)
            return cashback

        return 0


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    pass


class VNPayGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print("Xác thực thanh toán bằng Duck Typing thành công!")


class ViettelMoneyGateway:
    def execute_pay(self, account, amount):
        print(f"[Hệ thống Viettel Money]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        print("Xác thực thanh toán bằng Duck Typing thành công!")


def process_payment(payment_gateway, account, amount):
    try:
        payment_gateway.execute_pay(account, amount)
        print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
        print(f"Số dư mới: {account.balance:,.0f} VND.")
    except AttributeError:
        print("Cổng thanh toán không hợp lệ hoặc chưa được tích hợp.")
    except ValueError as error:
        print(f"Thanh toán thất bại: {error}")


def choose_current_account(accounts):
    if len(accounts) == 0:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return None

    print("\n--- DANH SÁCH TÀI KHOẢN ---")

    for index, account in enumerate(accounts, start=1):
        print(
            f"{index}. {account.account_number} - "
            f"{account.owner_name} - "
            f"{account.balance:,.0f} VND"
        )

    try:
        choice = int(input("Chọn tài khoản: "))

        if choice < 1 or choice > len(accounts):
            print("Lựa chọn không hợp lệ.")
            return None

        return accounts[choice - 1]

    except ValueError:
        print("Vui lòng nhập số.")
        return None


def create_account(accounts):
    print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
    print("1. Savings Account (Tài khoản Tiết kiệm)")
    print("2. Credit Account (Tài khoản Tín dụng)")
    print("3. Hybrid Account (Tài khoản Đa năng)")

    account_type = input("Chọn loại tài khoản (1-3): ")

    try:
        account_number = input("Nhập số tài khoản 10 chữ số: ")
        owner_name = input("Nhập tên chủ tài khoản: ")

        if account_type == "1":
            interest_rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))

            account = SavingsAccount(
                account_number,
                owner_name,
                interest_rate
            )

            accounts.append(account)

            print("\nMở tài khoản Tiết kiệm thành công!")
            print(f"Chủ tài khoản: {account.owner_name}")

            return account

        elif account_type == "2":
            credit_limit = float(input("Nhập hạn mức tín dụng: "))

            account = CreditAccount(
                account_number,
                owner_name,
                credit_limit
            )

            accounts.append(account)

            print("\nMở tài khoản Tín dụng thành công!")
            print(f"Chủ tài khoản: {account.owner_name}")

            return account

        elif account_type == "3":
            interest_rate = float(input("Nhập lãi suất năm (ví dụ 0.05): "))

            account = HybridAccount(
                account_number,
                owner_name,
                interest_rate
            )

            accounts.append(account)

            print("\nMở tài khoản Hybrid thành công!")
            print(f"Chủ tài khoản: {account.owner_name}")

            return account

        else:
            print("Loại tài khoản không hợp lệ.")
            return None

    except ValueError as error:
        print(f"Lỗi: {error}")
        return None


def show_account_info(current_account):
    if current_account is None:
        print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
        return

    print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
    print(f"Loại tài khoản: {type(current_account).__name__}")

    current_account.show_basic_info()

    if isinstance(current_account, SavingsAccount):
        print(f"Lãi suất: {current_account.interest_rate * 100}% / năm")

    if isinstance(current_account, CreditAccount):
        print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")

    print("\n--- MRO (Method Resolution Order) ---")

    for item in type(current_account).mro():
        print(item.__name__)


def transaction(current_account):
    if current_account is None:
        print("Vui lòng mở hoặc chọn tài khoản trước.")
        return

    print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
    print("1. Nạp tiền")
    print("2. Rút tiền")

    transaction_type = input("Chọn giao dịch (1-2): ")

    try:
        amount = float(input("Nhập số tiền: ").replace(",", ""))

        if transaction_type == "1":
            current_account.deposit(amount)

            cashback = 0

            if isinstance(current_account, DigitalPremiumMixin):
                cashback = current_account.cashback_reward(amount)

            print("Nạp tiền thành công!")

            if cashback > 0:
                print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND)!")

            print(f"Số dư mới: {current_account.balance:,.0f} VND")

        elif transaction_type == "2":
            result = current_account.withdraw(amount)

            print("Rút tiền thành công!")
            print(f"Số tiền rút: {amount:,.0f} VND")

            if isinstance(current_account, SavingsAccount):
                print(f"Phí phạt rút trước hạn (2%): {result:,.0f} VND")

            print(f"Số dư còn lại: {current_account.balance:,.0f} VND")

        else:
            print("Lựa chọn không hợp lệ.")

    except ValueError as error:
        print(f"Giao dịch thất bại: {error}")


def apply_interest(current_account):
    if current_account is None:
        print("Vui lòng mở hoặc chọn tài khoản trước.")
        return

    if not isinstance(current_account, SavingsAccount):
        print("Tài khoản này không hỗ trợ tính lãi suất.")
        return

    print("\n--- TÍNH LÃI ĐỊNH KỲ ---")

    old_balance = current_account.balance
    interest_money = current_account.apply_interest()

    print(f"Số dư trước tính lãi: {old_balance:,.0f} VND")
    print(f"Lãi suất năm: {current_account.interest_rate * 100}%")
    print(f"Tiền lãi nhận được: +{interest_money:,.0f} VND")
    print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,.0f} VND")


def compare_accounts(accounts, current_account):
    if current_account is None:
        print("Vui lòng mở hoặc chọn tài khoản trước.")
        return

    if len(accounts) < 2:
        print("Cần ít nhất 2 tài khoản để so sánh.")
        return

    print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN ---")

    for account in accounts:
        if account != current_account:
            print(
                f"{account.account_number} - "
                f"{account.owner_name} - "
                f"{account.balance:,.0f} VND"
            )

    account_number = input("Nhập số tài khoản đối ứng: ")

    other_account = None

    for account in accounts:
        if account.account_number == account_number:
            other_account = account
            break

    if other_account is None:
        print("Không tìm thấy tài khoản.")
        return

    if other_account == current_account:
        print("Không thể so sánh với chính tài khoản hiện tại.")
        return

    print(
        f"\nTài khoản A: {current_account.owner_name} "
        f"({current_account.balance:,.0f} VND)"
    )

    print(
        f"Tài khoản B: {other_account.owner_name} "
        f"({other_account.balance:,.0f} VND)"
    )

    if current_account < other_account:
        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
    else:
        print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A KHÔNG NHỎ HƠN số dư tài khoản B.")

    total_balance = current_account + other_account

    print(
        f"[Kết quả Tổng hợp (__add__)]: "
        f"Tổng số tiền sở hữu của cả 2 tài khoản là: {total_balance:,.0f} VND."
    )


def payment_menu(current_account):
    if current_account is None:
        print("Vui lòng mở hoặc chọn tài khoản trước.")
        return

    print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
    print("1. Thanh toán qua VNPay")
    print("2. Thanh toán qua Viettel Money")

    choice = input("Chọn cổng thanh toán (1-2): ")

    try:
        amount = float(input("Nhập số tiền hóa đơn: ").replace(",", ""))

        if choice == "1":
            gateway = VNPayGateway()

        elif choice == "2":
            gateway = ViettelMoneyGateway()

        else:
            print("Cổng thanh toán không hợp lệ.")
            return

        process_payment(gateway, current_account, amount)

    except ValueError:
        print("Số tiền không hợp lệ.")


def main():
    accounts = []
    current_account = None

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới")
        print("2. Xem thông tin & Kiểm tra MRO")
        print("3. Giao dịch Nạp / Rút tiền")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Gộp tài khoản & So sánh")
        print("6. Thanh toán hóa đơn qua Cổng trung gian")
        print("7. Thoát chương trình")
        print("==============================================")

        choice = input("Chọn chức năng (1-7): ")

        if choice == "1":
            new_account = create_account(accounts)

            if new_account is not None:
                current_account = new_account

        elif choice == "2":
            if current_account is None and len(accounts) > 0:
                current_account = choose_current_account(accounts)

            show_account_info(current_account)

        elif choice == "3":
            if current_account is None and len(accounts) > 0:
                current_account = choose_current_account(accounts)

            transaction(current_account)

        elif choice == "4":
            apply_interest(current_account)

        elif choice == "5":
            compare_accounts(accounts, current_account)

        elif choice == "6":
            payment_menu(current_account)

        elif choice == "7":
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break

        else:
            print("Chức năng không hợp lệ. Vui lòng chọn từ 1 đến 7.")


if __name__ == "__main__":
    main()