import os

dataset_path = "Reduced_HaGRID"

print("\nIMAGE COUNT PER CLASS:\n")

for folder in os.listdir(dataset_path):

    folder_path = os.path.join(dataset_path, folder)

    if os.path.isdir(folder_path):

        count = len(os.listdir(folder_path))

        print(f"{folder}: {count}")