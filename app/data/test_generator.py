from app.data.data_generator import generate_dataset

data = generate_dataset(3)

for user in data:
    print(user)
    print("------")
