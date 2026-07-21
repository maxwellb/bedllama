import os
import sys
import glob
import re
from time import time
import numpy as np

def load_matrix(prefix):
    pattern = f"{prefix}-*.dat"
    # Look in "<current_directory>/data/" for files matching the pattern
    files = glob.glob(f"data/{pattern}")
    
    if not files:
        sys.stderr.write(f"Error: No data files found for {pattern}\n")
        sys.exit(1)
        
    arrays = []
    file_hashes = []
    
    for filepath in files:
        match = re.search(rf"{prefix}-([0-9A-V]+)\.", filepath)
        if match:
            file_hashes.append(match.group(1))
        else:
            sys.stderr.write(f"Error: Could not parse hash from {filepath}\n")
            sys.exit(1)
        vec = np.fromfile(filepath, dtype=np.float32)
        arrays.append(vec)
    
    # If arrays are not all the same length, we cannot stack them into a matrix
    if not all(len(arr) == len(arrays[0]) for arr in arrays):
        sys.stderr.write("Error: Not all embedding vectors have the same length.\n")
        sys.exit(1)
    
    return np.vstack(arrays), file_hashes

def main():
    # 1. Rebuild matrices back into working memory
    Q_matrix, query_hashes = load_matrix("query")
    D_matrix, doc_hashes = load_matrix("document")
    
    # 2. Compute similarity grid for every permutation via dot product
    similarity_grid = np.dot(Q_matrix, D_matrix.T)
    
    # 3. Determine sorting index criteria based on the first query row (index 0)
    sort_indices = np.argsort(similarity_grid[0, :])[::-1]
    
    # 4. Sort the document hashes array and matrix columns using the sort_indices
    sorted_doc_hashes = [doc_hashes[i] for i in sort_indices]
    sorted_similarity_grid = similarity_grid[:, sort_indices]
    
    # 5. Calculate spacing constraints dynamically for perfect column layout alignment
    first_col_label = "document\\query"
    # Find the longest document identifier length to configure the left-hand column margin
    max_doc_len = max(len(h) for h in sorted_doc_hashes)
    first_col_width = max(len(first_col_label), max_doc_len)
    
    # Determine the column width for value data based on query hashes (minimum width of 10 for standard floats)
    col_widths = [max(10, len(q_hash)) for q_hash in query_hashes]
    
    # 6. Output formatted text matrix
    # Header Row: Pad 'document\query' to the left-column width, then pad each query hash
    header_str = first_col_label.ljust(first_col_width)
    for q_idx, q_hash in enumerate(query_hashes):
        header_str += "  " + q_hash.rjust(col_widths[q_idx])
    print(header_str)
    
    # Data Rows: Right-zero-pad floating values to 4 decimal places, then left-space-pad to match header widths
    for d_idx, d_hash in enumerate(sorted_doc_hashes):
        row_str = d_hash.ljust(first_col_width)
        for q_idx in range(len(query_hashes)):
            # Force 4 decimal places (right-zero-padding)
            val_str = f"{sorted_similarity_grid[q_idx, d_idx]:.4f}"
            # Left-space-pad the result to sit perfectly aligned beneath the column hash
            row_str += "  " + val_str.rjust(col_widths[q_idx])
        print(row_str)
    
    # Rename/move "data" to "data_<timestamp>"
    timestamp = int(time())
    archive_dir = f"data_{timestamp}"
    os.rename("data", archive_dir)
    print(f"\nArchived the 'data' directory as {archive_dir}.")

if __name__ == "__main__":
    main()
