# data_types
# String data types

# literal assignment
first = "Hasan"
last  = "Dag"


print(type(first))
print(type(first)==str)
print(isinstance(first,str))

# constructor function
pizza = str("Pepperoni")
print(type(pizza))
print(type(pizza)==str)
print(isinstance(pizza,str))

# Concatenation
fullname = first + " " + last
print(fullname)

fullname +="!"
print(fullname)

# Casting a number to a string
decade = str(1980)
print(type(decade))
print(decade)

statement = "I like rock musing from the " + decade + "s." 
print(statement)

# Multiple lines
multiline = """
Hey, how are you?

I was just checking in.

........ All good?
"""
print(multiline)

# Escaping a special character
sentence = 'I\'m back at work! \tHey! \n\nWhere\'s this at \\located'
print(sentence)


print(first)
print(first.lower())
print(first.upper())


print(multiline.title())
print(multiline.replace("good","ok"))
print(multiline)