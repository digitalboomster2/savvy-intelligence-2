from app.data.data_generator import generate_dataset, save_dataset_to_csv

data = generate_dataset(3)
save_dataset_to_csv(data, "synthetic_users.csv")