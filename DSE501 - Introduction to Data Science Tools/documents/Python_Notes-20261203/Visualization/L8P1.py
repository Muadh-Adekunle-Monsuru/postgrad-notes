# Let us write a python program that obtaines a sentence from 
# user and prints the histogram of digits in the sentence. 

# Prompt use to enter a sentence
sentence = input("Please enter a sentence with some digits in it\n")

# create a list of digits and initialize to zero
digits = [0]*10

# let us scan the sentence character by character and increase the digit
# count when encountered a digit
for i in sentence:
	print(i)