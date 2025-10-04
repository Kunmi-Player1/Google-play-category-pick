from pathlib import Path

def main():

    root = Path(__file__).parents[1]

    dirs = [
        "data/raw",
        "data/processed",
        "notebooks",
        "src",
        "reports/figures",
        "saved_models",
        "scripts",
    ]

    for dir in dirs:
        path = root/dir
        path.mkdir(parents = True, exist_ok = True)
        (path/".gitkeep").touch(exist_ok = True)

    (root/"README.md").touch(exist_ok = True)

if __name__ == "__main__":
    main()

