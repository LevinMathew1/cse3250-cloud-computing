# SSH commands 
ssh -i labsuser.pem ec2-user@<ip>
# copying files to ec2
scp -i labsuser.pem -r ./hw02 ec2-user@<ip>

# cmds for looking through ec2 files and running flask app 
ls 
cd hw02 
python3 app.py 

# finding if python was installed
which python