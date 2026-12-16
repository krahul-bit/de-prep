from dataclasses import dataclass

class Employee:
    def __init__(self, name, monthly_salary):
        self.name = name
        self.monthly_salary = monthly_salary

    def __repr__(self) -> str:
        return f"Employee({self.name!r}, {self.monthly_salary})"

    @property
    def email(self):
        return self.name+"@gmail.com"

    def annual_salary(self):
        return self.monthly_salary * 12

e = Employee("Asha", 5000)
print(e.annual_salary())
print(e.email.lower())

@dataclass
class Order:
    id: int
    amount: float
    status: str

orders = [Order(1, 300, "paid"), Order(2, 50, "pending"),Order(3, 500, "paid"), Order(4, 60, "pending"), Order(5, 6000, "pending") ]
for order_details in sorted(orders, key=lambda o: o.amount):
    print(order_details)




class Manager(Employee):
    def __init__(self, name, monthly_salary, reports):
        super().__init__(name, monthly_salary)
        self.reports = reports

    def annual_salary(self):
        return round(super().annual_salary()*1.1,2)

j = Manager("Asha",10000,[e, Employee("Alicia", 8000)])
k= Manager("Ravi", 10000, [e, Employee("Ben", 4000)])
print(j.annual_salary())
print(j.__repr__())

print(k.annual_salary())
print(k.__repr__())
