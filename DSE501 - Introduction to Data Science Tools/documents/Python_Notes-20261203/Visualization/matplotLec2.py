# Customaziton of axis etc
import numpy as np
import matplotlib.pyplot as plt

years = [2014, 2015, 2016, 2017,
         2018, 2019, 2020, 2021]

income = [55, 56, 62, 61,
         72, 72, 73, 75]

income_ticks = list(range(50,81,2))

plt.plot(years,income)
#putting title, labes for axis etc
#plt.title("Income of John in USD")
plt.title("Income of John in USD",fontsize=30,fontname="Arial")
plt.xlabel("Year")
plt.ylabel("Yearly income in USD")
plt.yticks(income_ticks,[f"{x}k USD" for x in income_ticks])
plt.show()

# 
# plt.xlabel("Year")
# plt.ylabel("Yearly income in USD")
# plt.yticks(income_ticks,[f"{x}k USD" for x in income_ticks])
#plt.show()



