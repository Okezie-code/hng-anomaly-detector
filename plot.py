import matplotlib.pyplot as plt

rates = []
timestamps = []

with open("audit.log") as f:
    for i, line in enumerate(f):
        if "rate=" in line:
            rate = float(line.split("rate=")[1].split("|")[0])
            rates.append(rate)
            timestamps.append(i)

plt.figure(figsize=(10,5))
plt.plot(timestamps, rates)
plt.title("Traffic Baseline Over Time")
plt.xlabel("Time Steps")
plt.ylabel("Requests per Second")
plt.grid()

plt.savefig("baseline.png")
#plt.show()
