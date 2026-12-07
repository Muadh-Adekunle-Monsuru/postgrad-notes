class Person:

   outsideTemperature = 18
   #  def __init__(self):          # Constructor
   #     self.name = "Hasan"
   #     self.age = 60

   def __init__(self,name,age,gender):          # Constructor
      self.name = name
      self.age = age
      self.gender = gender

   def __str__(self):
         return "Name: {}, Age: {}, Gender: {}".format(self.name,self.age,self.gender)

   def updateTemperature(self):
      Person.outsideTemperature +=2
    
# Object creation (instantiation of a class)
aPerson = Person("Hasan", 60, "M")
print("Printing all properties of the object at once: **************************************")
print(aPerson)

print("Printing all properties of the object one at a time :**************************************")
print(aPerson.name)
print(aPerson.age)
print(aPerson.gender)
print("The outside temp. is now ", Person.outsideTemperature, " chaning by adding 2")
aPerson.updateTemperature()
print("I am aPerson and temp is: ",Person.outsideTemperature)

anotherPerson = Person("Jane", 50, "F")
print(anotherPerson.age) 
print(anotherPerson.gender) 
print(anotherPerson.name) 
print("I am anotherPerson and temp is: ", Person.outsideTemperature)


