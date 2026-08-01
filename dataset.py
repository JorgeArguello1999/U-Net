import os
import urllib.request
import zipfile
import shutil
from pathlib import Path

# Dictionary containing the dataset URLs
"""
# Another datasets
DATASET_URLS = {
    "2D": {
        "DIC-C2DH-HeLa": {
            "test": "https://data.celltrackingchallenge.net/test-datasets/DIC-C2DH-HeLa.zip",
            "training": "https://data.celltrackingchallenge.net/training-datasets/DIC-C2DH-HeLa.zip"
        },
        "Fluo-N2DH-GOWT1": {
            "test": "https://data.celltrackingchallenge.net/test-datasets/Fluo-N2DH-GOWT1.zip",
            "training": "https://data.celltrackingchallenge.net/training-datasets/Fluo-N2DH-GOWT1.zip"
        },
        "PhC-C2DH-U373": {
            "test": "https://data.celltrackingchallenge.net/test-datasets/PhC-C2DH-U373.zip",
            "training": "https://data.celltrackingchallenge.net/training-datasets/PhC-C2DH-U373.zip"
        }
    },
    "3D": {
        "Fluo-N3DH-CE": {
            "test": "https://data.celltrackingchallenge.net/test-datasets/Fluo-N3DH-CE.zip",
            "training": "https://data.celltrackingchallenge.net/training-datasets/Fluo-N3DH-CE.zip"
        }
    }
}
"""
DATASET_URLS = {
    "2D": {
        "DIC-C2DH-HeLa": {
            "test": "https://data.celltrackingchallenge.net/test-datasets/DIC-C2DH-HeLa.zip",
            "training": "https://data.celltrackingchallenge.net/training-datasets/DIC-C2DH-HeLa.zip"
        }
    },
}

# Get the base directory of the project
BASE_DIR = Path(__file__).resolve().parent
DATASET_DIR = BASE_DIR


def get_dataset_urls():
    """Returns the dataset URLs dictionary."""
    return DATASET_URLS


def create_directories():
    """
    Verifies if the dataset directories exist in the root path and
    creates <dataset_name>/data/ directories if they do not exist.
    """
    print("Verifying and creating dataset directory structure...")
    urls = get_dataset_urls()
    for dim in ["2D", "3D"]:
        for name in urls[dim].keys():
            path = BASE_DIR / name / "data"
            path.mkdir(parents=True, exist_ok=True)
            print(f" - [{dim}] {name} data path: {path}")
    print("Directory structure ready.\n")



def download_file(url, dest_path):
    """
    Downloads a file from a URL and saves it to dest_path.
    Shows the download progress in the console.
    """
    print(f"Downloading from: {url}")
    print(f"Saving to: {dest_path}")
    
    # Callback function to show download progress
    def reporthook(block_num, block_size, total_size):
        read_so_far = block_num * block_size
        if total_size > 0:
            percent = min(100, read_so_far * 100 / total_size)
            # Convert to MB for better visualization
            read_mb = read_so_far / (1024 * 1024)
            total_mb = total_size / (1024 * 1024)
            print(f"\rProgress: {percent:.1f}% ({read_mb:.2f} MB / {total_mb:.2f} MB)", end="")
        else:
            print(f"\rDownloading: {read_so_far} bytes", end="")

    try:
        # Download with progress callback
        urllib.request.urlretrieve(url, str(dest_path), reporthook)
        print("\nDownload completed successfully!\n")
        return True
    except Exception as e:
        print(f"\nError downloading file: {e}\n")
        # If a corrupt file was partially downloaded, remove it
        if dest_path.exists():
            dest_path.unlink()
        return False


def is_dataset_extracted(dim, name, split):
    """
    Checks if a specific dataset is already extracted in its target directory.
    Expected structure: {name}/data/{split}/
    """
    target_dir = BASE_DIR / name / "data" / split
    # Consider it extracted if the directory exists and is not empty
    if target_dir.exists() and any(target_dir.iterdir()):
        return True
    return False


def get_zip_path(dim, name, split):
    """
    Returns the local path for the zip file.
    File format: {name}/{name}_{split}.zip
    """
    return BASE_DIR / name / f"{name}_{split}.zip"



def download_datasets(prioritize_2d=True):
    """
    Downloads the dataset zip files if they are not already extracted.
    Prioritizes downloads based on prioritize_2d.
    """
    create_directories()
    urls = get_dataset_urls()
    
    # Define processing order of dimensions (2D or 3D)
    dimensions = ["2D", "3D"] if prioritize_2d else ["3D", "2D"]
    
    for dim in dimensions:
        print(f"=== Processing datasets for dimension: {dim} ===")
        datasets = urls[dim]
        
        for name, splits in datasets.items():
            for split, url in splits.items():
                # 1. Check if already extracted
                if is_dataset_extracted(dim, name, split):
                    print(f"Dataset [{dim}] {name} ({split}) is already extracted. Skipping download.")
                    continue
                
                zip_path = get_zip_path(dim, name, split)
                
                # 2. Check if the zip file already exists locally
                if zip_path.exists():
                    print(f"ZIP file '{zip_path.name}' already exists locally. No need to download again.")
                    continue
                
                # 3. Download the file
                print(f"Preparing download for [{dim}] {name} ({split})...")
                success = download_file(url, zip_path)
                if not success:
                    print(f"Failed to download [{dim}] {name} ({split}). Continuing with next...")


def extract_zip(zip_path, extract_to):
    """
    Extracts a zip file into the specified directory.
    Flattens the top-level directory of the zip if it contains a common root folder.
    """
    print(f"Extracting '{zip_path.name}' to '{extract_to}'...")
    try:
        extract_to.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
            members = zip_ref.infolist()
            
            # Check if all files share a common root folder in the zip archive
            first_member_parts = Path(members[0].filename).parts
            common_root = first_member_parts[0] if first_member_parts else None
            
            has_common_root = True
            if common_root:
                for member in members:
                    parts = Path(member.filename).parts
                    if not parts or parts[0] != common_root:
                        has_common_root = False
                        break
            else:
                has_common_root = False
                
            for member in members:
                parts = Path(member.filename).parts
                
                # Skip the root directory itself if it is just a directory entry
                if has_common_root and len(parts) == 1 and member.is_dir():
                    continue
                    
                # Construct target path discarding the common root folder
                if has_common_root and len(parts) > 1:
                    relative_path = Path(*parts[1:])
                else:
                    relative_path = Path(*parts)
                    
                target_path = extract_to / relative_path
                
                if member.is_dir():
                    target_path.mkdir(parents=True, exist_ok=True)
                else:
                    target_path.parent.mkdir(parents=True, exist_ok=True)
                    with zip_ref.open(member) as source, open(target_path, "wb") as target:
                        shutil.copyfileobj(source, target)
                        
        print(f"Successfully extracted '{zip_path.name}'!")
        return True
    except Exception as e:
        print(f"Error extracting '{zip_path.name}': {e}")
        return False


def extract_all_datasets(keep_zips=False):
    """
    Searches for downloaded zip files and extracts them into their respective
    directories (<name>/data/test/ or <name>/data/training/, etc.).
    If keep_zips is False (default), deletes zip files after successful extraction.
    """
    urls = get_dataset_urls()
    
    for dim in ["2D", "3D"]:
        datasets = urls[dim]
        for name, splits in datasets.items():
            for split in splits.keys():
                # Skip if already extracted
                if is_dataset_extracted(dim, name, split):
                    # If keep_zips is False and zip still exists, clean it up
                    zip_path = get_zip_path(dim, name, split)
                    if not keep_zips and zip_path.exists():
                        print(f"Deleting residual zip file: {zip_path.name}")
                        zip_path.unlink()
                    continue
                
                zip_path = get_zip_path(dim, name, split)
                
                if zip_path.exists():
                    target_dir = BASE_DIR / name / "data" / split
                    success = extract_zip(zip_path, target_dir)
                    
                    if success and not keep_zips:
                        print(f"Deleting zip file to save space: {zip_path.name}")
                        zip_path.unlink()
                else:
                    print(f"Zip file '{zip_path.name}' not found to extract for [{dim}] {name} ({split}).")


def run_pipeline(prioritize_2d=True, keep_zips=False):
    """
    Runs the entire pipeline:
    1. Creates the required folder structure.
    2. Downloads missing datasets (prioritizing 2D or 3D).
    3. Extracts the corresponding zip files and deletes them (by default).
    """
    print("Starting dataset download and preparation pipeline...")
    # Step 1 and 2: Create folders and download
    download_datasets(prioritize_2d=prioritize_2d)
    
    # Step 3: Extract zip files
    print("\nStarting extraction phase...")
    extract_all_datasets(keep_zips=keep_zips)
    print("\nPipeline finished successfully!")


def get_available_datasets():
    """
    Checks which datasets are extracted and available, returning a dictionary 
    with their absolute filesystem paths.
    
    Structure of returned dictionary:
    {
        "2D": {
            "DIC-C2DH-HeLa": {
                "test": Path("/.../DIC-C2DH-HeLa/data/test"),
                "training": Path("/.../DIC-C2DH-HeLa/data/training")
            },
            ...
        },
        "3D": { ... }
    }
    """
    available = {}
    urls = get_dataset_urls()
    
    for dim, datasets in urls.items():
        dim_dict = {}
        for name, splits in datasets.items():
            split_dict = {}
            for split in splits.keys():
                if is_dataset_extracted(dim, name, split):
                    split_dict[split] = BASE_DIR / name / "data" / split
            if split_dict:
                dim_dict[name] = split_dict
        if dim_dict:
            available[dim] = dim_dict
            
    return available


def check_datasets_status() -> bool:
    """
    Prints a status report of all datasets defined in the configuration,
    showing if they are missing, downloaded (zip), or extracted.
    Returns True if all datasets are extracted, False otherwise.
    """
    urls = get_dataset_urls()
    all_ready = True
    print("\n================== Dataset Status Report ==================")
    for dim, datasets in urls.items():
        print(f"\n[{dim} Datasets]")
        for name, splits in datasets.items():
            print(f"  * {name}:")
            for split in splits.keys():
                extracted = is_dataset_extracted(dim, name, split)
                zip_exists = get_zip_path(dim, name, split).exists()
                
                if extracted:
                    status = "EXTRACTED (Ready to use)"
                    path = BASE_DIR / name / "data" / split
                elif zip_exists:
                    status = "DOWNLOADED (Zip exists, not extracted)"
                    path = get_zip_path(dim, name, split)
                    all_ready = False
                else:
                    status = "MISSING (Not downloaded)"
                    path = "N/A"
                    all_ready = False
                
                print(f"    - {split.upper():<8}: {status}")
                if path != "N/A":
                    print(f"      Path: {path}")
    print("\n===========================================================")
    return all_ready

def get_datasets(dim:str=None, name:str=None, split:str=None) -> dict:
    urls = get_dataset_urls()
    if dim:
        if name:
            if split:
                return urls[dim][name][split]
            return urls[dim][name]
        return urls[dim]
def run_pipeline_for_dataset(target_name, keep_zips=False):
    """
    Runs the pipeline only for a specific dataset name (e.g. 'DIC-C2DH-HeLa').
    """
    print(f"Starting dataset download and preparation pipeline for {target_name}...")
    urls = get_dataset_urls()
    
    # Find the dimension (2D or 3D) for the target dataset
    target_dim = None
    for dim in ["2D", "3D"]:
        if target_name in urls[dim]:
            target_dim = dim
            break
            
    if not target_dim:
        print(f"Error: Dataset {target_name} not found in DATASET_URLS.")
        return
        
    # Create the directories
    base_path = BASE_DIR / target_name / "data"
    base_path.mkdir(parents=True, exist_ok=True)
    
    # Download
    splits = urls[target_dim][target_name]
    for split, url in splits.items():
        if is_dataset_extracted(target_dim, target_name, split):
            print(f"Dataset [{target_dim}] {target_name} ({split}) is already extracted. Skipping download.")
            continue
            
        zip_path = get_zip_path(target_dim, target_name, split)
        if zip_path.exists():
            print(f"ZIP file '{zip_path.name}' already exists locally. No need to download again.")
        else:
            print(f"Preparing download for [{target_dim}] {target_name} ({split})...")
            download_file(url, zip_path)
            
        # Extract
        if zip_path.exists():
            target_dir = BASE_DIR / target_name / "data" / split
            success = extract_zip(zip_path, target_dir)
            if success and not keep_zips:
                print(f"Deleting zip file to save space: {zip_path.name}")
                zip_path.unlink()
                
    print(f"\nPipeline for {target_name} finished successfully!")


if __name__ == "__main__":
    # Print status report and check if any datasets are missing/unextracted
    all_ready = check_datasets_status()
    if not all_ready:
        try:
            response = input("\nSome datasets are missing or not extracted. Do you want to download and extract them now? [y/N]: ").strip().lower()
            if response in ["y", "yes"]:
                run_pipeline(prioritize_2d=True, keep_zips=False)
                print("\nUpdated status:")
                check_datasets_status()
            else:
                print("\nSetup cancelled. Some datasets remain missing or unextracted.")
        except KeyboardInterrupt:
            print("\nSetup cancelled.")
    else:
        print("\nAll datasets are ready to use!")

