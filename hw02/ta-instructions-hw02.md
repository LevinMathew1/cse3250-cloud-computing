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

# installing python and pip and flask 
sudo yum install -y python3 python3-pip
pip install flask

# The GHA that worked on commit  4d84c84 that is the main one before i restarted 