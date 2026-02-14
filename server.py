#server.py
import socketserver
import os

DATA_FILE = "data.txt"

# -------------------------------
# Utility Functions
# -------------------------------
def valid_age(age):
    try:
        n = int(age)
        return 1 <= n <= 120
    except:
        return False

def valid_phone(phone):
    if phone == "":
        return True
    if len(phone) != 8 or phone[3] != '-':
        return False
    prefix = phone[:3]
    if prefix not in ['394', '426', '901', '514']:
        return False
    return phone[:3].isdigit() and phone[4:].isdigit()

def load_database():
    db = {}
    skipped = []
    if not os.path.exists(DATA_FILE):
        return db, ["data.txt not found."]
    with open(DATA_FILE, "r") as f:
        for line_num, line in enumerate(f, 1):
            parts = [x.strip() for x in line.strip().split("|")]
            if len(parts) != 4:
                skipped.append(f"Line {line_num}: invalid number of fields")
                continue
            name, age, addr, phone = parts
            if not name:
                skipped.append(f"Line {line_num}: missing name")
                continue
            if name.lower() in db:
                skipped.append(f"Line {line_num}: duplicate name")
                continue
            if age and not valid_age(age):
                skipped.append(f"Line {line_num}: invalid age")
                continue
            if not valid_phone(phone):
                skipped.append(f"Line {line_num}: invalid phone")
                continue
            db[name.lower()] = (name, age, addr, phone)
    return db, skipped

# -------------------------------
# Request Handler
# -------------------------------
class DBRequestHandler(socketserver.BaseRequestHandler):
    def handle(self):
        global db
        data = self.request.recv(1024).decode().strip()
        parts = data.split('|')
        cmd = parts[0].upper()

        if cmd == "FIND":
            name = parts[1].lower()
            if name in db:
                name, age, addr, phone = db[name]
                reply = f"Customer found:\nName: {name}\nAge: {age}\nAddress: {addr}\nPhone: {phone}"
            else:
                reply = "Customer not found."

        elif cmd == "ADD":
            name, age, addr, phone = [x.strip() for x in parts[1:]]
            if name.lower() in db:
                reply = "Customer already exists."
            elif not valid_age(age):
                reply = "Invalid age. Must be 1-120."
            elif not valid_phone(phone):
                reply = "Invalid phone format."
            else:
                db[name.lower()] = (name, age, addr, phone)
                reply = "Customer added successfully."

        elif cmd == "DELETE":
            name = parts[1].lower()
            if name in db:
                del db[name]
                reply = "Customer deleted."
            else:
                reply = "Customer does not exist."

        elif cmd == "UPDATE_AGE":
            name, new_age = parts[1].lower(), parts[2]
            if name not in db:
                reply = "Customer not found."
            elif not valid_age(new_age):
                reply = "Invalid age value."
            else:
                n, _, a, p = db[name]
                db[name] = (n, new_age, a, p)
                reply = "Age updated."

        elif cmd == "UPDATE_ADDR":
            name, new_addr = parts[1].lower(), parts[2]
            if name not in db:
                reply = "Customer not found."
            else:
                n, ag, _, p = db[name]
                db[name] = (n, ag, new_addr, p)
                reply = "Address updated."

        elif cmd == "UPDATE_PHONE":
            name, new_phone = parts[1].lower(), parts[2]
            if name not in db:
                reply = "Customer not found."
            elif not valid_phone(new_phone):
                reply = "Invalid phone number."
            else:
                n, ag, a, _ = db[name]
                db[name] = (n, ag, a, new_phone)
                reply = "Phone number updated."

        elif cmd == "REPORT":
            if not db:
                reply = "Database empty."
            else:
                sorted_list = sorted(db.values(), key=lambda x: x[0].lower())
                lines = [f"{'Name':<10} {'Age':<5} {'Address':<20} {'Phone'}"]
                lines.append("-" * 50)
                for name, age, addr, phone in sorted_list:
                    lines.append(f"{name:<10} {age:<5} {addr:<20} {phone}")
                reply = "\n".join(lines)
        else:
            reply = "Invalid command."

        self.request.sendall(reply.encode())

# -------------------------------
# Main Server Setup
# -------------------------------
if __name__ == "__main__":
    db, skipped = load_database()
    print("Skipped Records:")
    for s in skipped:
        print(" -", s)
    print(f"\nLoaded {len(db)} valid records.")
    server = socketserver.ThreadingTCPServer(("localhost", 9999), DBRequestHandler)
    print("Server running on port 9999...")
    server.serve_forever()
