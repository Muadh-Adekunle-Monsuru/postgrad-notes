#!/usr/bin/awk -f
{
for(i=1;i<=length($0);i++){
	char = substr($0,i,1)
	count[char]++
}
count["\n"]++
}
END {

for(char in count){
	label = char
	if( char == "\n") label = "\\n"
	else if(char == "\t") label = "\\t"
	else if(char == " ") label == "SPACE"
	
	printf "%-5s:", label
	
	for(j=1;j<count[char];j++){
		printf "*"
	}
	printf "(%d) \n",count[char]
}
}
 