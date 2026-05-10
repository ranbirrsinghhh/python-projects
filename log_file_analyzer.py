import re
from collections import Counter, defaultdict
from datetime import datetime

LOG_FILE = "server.log"

class LogAnalyzer:
    def __init__(self, log_file):
        self.log_file = log_file
        self.total_requests = 0
        self.status_codes = Counter()
        self.ip_addresses = Counter()
        self.requested_pages = Counter()
        self.errors = []
        self.hourly_traffic = defaultdict(int)

    def parse_log_line(self, line):
        pattern = r'(\d+\.\d+\.\d+\.\d+) .* \[(.*?)\] "(.*?)" (\d{3}) (\d+)'

        match = re.match(pattern, line)

        if match:
            ip = match.group(1)
            timestamp = match.group(2)
            request = match.group(3)
            status = match.group(4)
            size = match.group(5)

            return {
                "ip": ip,
                "timestamp": timestamp,
                "request": request,
                "status": status,
                "size": size
            }

        return None

    def analyze(self):
        try:
            with open(self.log_file, "r") as file:

                for line in file:
                    data = self.parse_log_line(line)

                    if data:
                        self.total_requests += 1

                        self.status_codes[data["status"]] += 1
                        self.ip_addresses[data["ip"]] += 1

                        request_parts = data["request"].split()

                        if len(request_parts) >= 2:
                            page = request_parts[1]
                            self.requested_pages[page] += 1

                        if data["status"].startswith("4") or data["status"].startswith("5"):
                            self.errors.append(data)

                        try:
                            dt = datetime.strptime(
                                data["timestamp"].split()[0],
                                "%d/%b/%Y:%H:%M:%S"
                            )

                            hour = dt.strftime("%Y-%m-%d %H:00")
                            self.hourly_traffic[hour] += 1

                        except:
                            pass

        except FileNotFoundError:
            print("Log file not found.")

    def generate_report(self):
        print("\n========== LOG ANALYSIS REPORT ==========\n")

        print(f"Total Requests: {self.total_requests}\n")

        print("Status Codes:")
        for code, count in self.status_codes.items():
            print(f"{code}: {count}")

        print("\nTop 5 IP Addresses:")
        for ip, count in self.ip_addresses.most_common(5):
            print(f"{ip}: {count} requests")

        print("\nTop 5 Requested Pages:")
        for page, count in self.requested_pages.most_common(5):
            print(f"{page}: {count} requests")

        print(f"\nTotal Errors: {len(self.errors)}")

        print("\nHourly Traffic:")
        for hour, count in sorted(self.hourly_traffic.items()):
            print(f"{hour} -> {count} requests")

        print("\n=========================================\n")


if __name__ == "__main__":
    analyzer = LogAnalyzer(LOG_FILE)
    analyzer.analyze()
    analyzer.generate_report()