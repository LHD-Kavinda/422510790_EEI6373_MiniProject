# Import libraries
import utils.session
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# Simulation setup and parameters
np.random.seed(42)

total_patients = 100

# Interarrival times
inter_arrival = np.random.exponential(scale=6.0, size=total_patients)
arrival_times = np.cumsum(inter_arrival)

# Service times 
service_times = np.random.exponential(scale=5.0, size=total_patients)


# M/M/1 
start_m1 = np.zeros(total_patients)
end_m1 = np.zeros(total_patients)
wait_m1 = np.zeros(total_patients)

for i in range(total_patients):
    if i == 0:
        start_m1[i] = arrival_times[i]
    else:
        # Service starts when patient arrives OR when previous patient finishes
        start_m1[i] = max(arrival_times[i], end_m1[i-1])
    
    wait_m1[i] = start_m1[i] - arrival_times[i]
    end_m1[i] = start_m1[i] + service_times[i]

sys_time_m1 = wait_m1 + service_times
throughput_m1 = total_patients / (end_m1[-1] / 60.0)



# M/M/2 

start_m2 = np.zeros(total_patients)
end_m2 = np.zeros(total_patients)
wait_m2 = np.zeros(total_patients)
server_free_times = [0.0, 0.0]  # Array tracking when each of the 2 counters is free

for i in range(total_patients):
    # Find the earliest available counter
    earliest_counter = 0 if server_free_times[0] <= server_free_times[1] else 1
    
    start_m2[i] = max(arrival_times[i], server_free_times[earliest_counter])
    wait_m2[i] = start_m2[i] - arrival_times[i]
    end_m2[i] = start_m2[i] + service_times[i]
    
    # Update the availability time for the used counter
    server_free_times[earliest_counter] = end_m2[i]

sys_time_m2 = wait_m2 + service_times
throughput_m2 = total_patients / (max(server_free_times) / 60.0)


# Generate CSV file

df = pd.DataFrame({
    'Patient_ID': [f'P-{i+1:03d}' for i in range(total_patients)],
    'Arrival_Time_min': arrival_times.round(2),
    'Service_Time_min': service_times.round(2),
    'MM1_Wait_Time_min': wait_m1.round(2),
    'MM1_System_Time_min': sys_time_m1.round(2),
    'MM2_Wait_Time_min': wait_m2.round(2),
    'MM2_System_Time_min': sys_time_m2.round(2)
})

csv_filename = "opd_simulation_results.csv"
df.to_csv(csv_filename, index=False)


# 5. Console Output

mm1_target_met = np.sum(wait_m1 <= 10.0)
mm2_target_met = np.sum(wait_m2 <= 10.0)

output = [
    "=====================================================================",
    "1-SERVER OPD SYSTEM RESULTS (M/M/1 - CURRENT BASELINE)",
    "=====================================================================",
    f"Patients               : {total_patients}",
    f"Average Waiting Time   : {np.mean(wait_m1):.2f} minutes",
    f"Maximum Waiting Time   : {np.max(wait_m1):.2f} minutes",
    f"Average Time in System : {np.mean(sys_time_m1):.2f} minutes",
    f"Average Service Time   : {np.mean(service_times):.2f} minutes",
    f"Throughput             : {throughput_m1:.2f} patients/hour",
    "",
    "=====================================================================",
    "2-SERVER OPD SYSTEM RESULTS (M/M/2 - PROPOSED MODIFICATION)",
    "=====================================================================",
    f"Patients               : {total_patients}",
    f"Average Waiting Time   : {np.mean(wait_m2):.2f} minutes",
    f"Maximum Waiting Time   : {np.max(wait_m2):.2f} minutes",
    f"Average Time in System : {np.mean(sys_time_m2):.2f} minutes",
    f"Average Service Time   : {np.mean(service_times):.2f} minutes",
    f"Throughput             : {throughput_m2:.2f} patients/hour",
    "",
    "=====================================================================",
    "PATIENT WAIT TIME PERFORMANCE (< 10 MIN TARGET)",
    "=====================================================================",
    f"Total Patients         : {total_patients}",
    f"1-Server Target Met    : {mm1_target_met} patients ({mm1_target_met/total_patients*100:.1f}%)",
    f"2-Server Target Met    : {mm2_target_met} patients ({mm2_target_met/total_patients*100:.1f}%)",
    "",
    "=====================================================================",
    "SIMULATION FINISHED SUCCESSFULLY",
    "=====================================================================",
    "",
    "Generated files:",
    f"1. {csv_filename}",
    "2. average_waiting_time.png",
    "3. average_time_in_system.png",
    "4. patient_distribution.png"
]

print('\n'.join(output))


# 6. Generate Visualizations

# Chart 1 - Average Waiting Time Comparison chart
plt.figure(figsize=(7, 5))
bars = plt.bar(['1 Server (M/M/1)', '2 Servers (M/M/2)'], 
               [np.mean(wait_m1), np.mean(wait_m2)], 
               color=['#d9534f', '#5cb85c'], width=0.5)
plt.title('Average Waiting Time Comparison', fontsize=12, fontweight='bold')
plt.ylabel('Waiting Time (Minutes)', fontsize=10)
plt.axhline(10, color='red', linestyle='--', label='10-Min Target Limit')
plt.grid(axis='y', linestyle=':', alpha=0.7)

for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2.0, yval + 0.5, f"{yval:.2f} min", ha='center', va='bottom', fontweight='bold')

plt.legend()
plt.tight_layout()
plt.savefig('average_waiting_time.png', dpi=300)
plt.close()

# Chart 2 - Average Time in System Comparison chart
plt.figure(figsize=(7, 5))
bars = plt.bar(['1 Server (M/M/1)', '2 Servers (M/M/2)'], 
               [np.mean(sys_time_m1), np.mean(sys_time_m2)], 
               color=['#f0ad4e', '#0275d8'], width=0.5)
plt.title('Average Total Time in System Comparison', fontsize=12, fontweight='bold')
plt.ylabel('Time in System (Minutes)', fontsize=10)
plt.grid(axis='y', linestyle=':', alpha=0.7)

for bar in bars:
    yval = bar.get_height()
    plt.text(bar.get_x() + bar.get_width()/2.0, yval + 0.5, f"{yval:.2f} min", ha='center', va='bottom', fontweight='bold')

plt.tight_layout()
plt.savefig('average_time_in_system.png', dpi=300)
plt.close()

# Chart 3 - Patient Distribution (Target Met vs Failed)s
plt.figure(figsize=(8, 5))
categories = ['1 Server (M/M/1)', '2 Servers (M/M/2)']
within_target = [mm1_target_met, mm2_target_met]
exceeded_target = [total_patients - mm1_target_met, total_patients - mm2_target_met]

bar1 = plt.bar(categories, within_target, label='Wait Time ≤ 10 mins (Target Met)', color='#5cb85c', width=0.45)
bar2 = plt.bar(categories, exceeded_target, bottom=within_target, label='Wait Time > 10 mins (Target Failed)', color='#d9534f', width=0.45)

plt.title('Patient Distribution by Target Wait Time Threshold (500 Patients)', fontsize=12, fontweight='bold')
plt.ylabel('Number of Patients', fontsize=10)
plt.legend(loc='upper right')
plt.grid(axis='y', linestyle=':', alpha=0.7)

# Add data labels inside the stacked bars
for i in range(len(categories)):
    plt.text(i, within_target[i]/2, f"{within_target[i]}", ha='center', va='center', color='white', fontweight='bold')
    if exceeded_target[i] > 0:
        plt.text(i, within_target[i] + exceeded_target[i]/2, f"{exceeded_target[i]}", ha='center', va='center', color='white', fontweight='bold')

plt.tight_layout()
plt.savefig('patient_distribution.png', dpi=300)
plt.close()
