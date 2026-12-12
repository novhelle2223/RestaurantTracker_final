class Person:
    def __init__(self, first_name="", last_name="", phone_num="", person_id=None):
        self.id = person_id
        self.first_name = first_name.strip()
        self.last_name = last_name.strip()
        self.phone_num = phone_num.strip()

    def show_info(self):
        return f"{self.first_name} {self.last_name} | {self.phone_num}"


class Customer(Person):
    def __init__(self, first_name="", last_name="", phone_num="", email="",
                 guest_count=1, notes="", customer_id=None):
        super().__init__(first_name, last_name, phone_num, customer_id)
        self.email = email.strip()
        self.guest_count = int(guest_count)
        self.notes = notes.strip()

    def show_info(self):
        return (f"{super().show_info()} | {self.email} | "
                f"{self.guest_count} guest(s) | {self.notes}")


class Admin(Person):
    def __init__(self, username, password, first_name="", last_name="", person_id=None):
        super().__init__(first_name, last_name, person_id=person_id)
        self.username = username.strip()
        self.__password = password

    def check_password(self, password):
        return self.__password == password
