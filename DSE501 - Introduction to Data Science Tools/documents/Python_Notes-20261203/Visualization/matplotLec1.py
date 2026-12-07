import numpy as np
import matplotlib.pyplot as plt

# x_data = np.random.random(50)*100
# y_data = np.random.random(50)*100


# # ## Plotting
# # plt.scatter(x_data,y_data)
# plt.scatter(x_data,y_data,c="r",marker="*",s=150)
# plt.show()


#Let us have line plot /default is plot()
# years = [2006+x for x in range(16)]
# weights =[80, 85, 81, 75, 98, 101, 121, 84, 83, 84, 79, 90, 91,103, 151, 160]
#plt.plot(years,weights)

#plt.plot(years,weights,c="red",lw=10, linestyle="--") # c = "r", "b" etc.)
# plt.plot(years,weights,"r--",lw=30) # this also works here
# plt.show()

#Bar plots for categorical data
# x = ["C++","C#","Python","Java","Go"]
# y = [20, 50, 140, 1 ,45]
# #plt.bar(x,y)
# plt.bar(x,y,align="edge",color="r",width=0.5,edgecolor="g",lw=5) #makes the name start from edge not centered
# plt.show()

# histogram, let us first generate random numbers
# ages = np.random.normal(20,1.5,1000)
# plt.hist(ages,
# bins=[ages.min(), 18, 21, ages.max()])
# plt.show()
# print(ages)


# # pie charts
# languages = ["C++","C#","Python","Java","Go"]
# votes= [20, 50, 14, 1 ,15]
# #plt.pie(votes,labels=languages)
# #plt.show()

# explodes=[0.25,0,0,0,0]
# plt.pie(votes,labels=languages,explode=explodes)
# plt.show()


# plt.pie(votes,labels=languages,explode=explodes,
# autopct="%.2f%%",pctdistance=1.3,startangle=90)
# plt.show()


# box plot
# heigths = np.random.normal(172,8,300)
# plt.boxplot(heigths)
# plt.show()

first = np.linspace(0,10,25)
second = np.linspace(10,200,25)
third = np.linspace(200,210,25)
fourth = np.linspace(210,230,25)

data = np.concatenate((first, second,third,fourth))
plt.boxplot(data)
plt.show()








