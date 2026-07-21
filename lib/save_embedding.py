import base64
import os
import sys
import json
import struct

def murmur3_32_unsigned(bytes):
    key = bytes
    length = len(key)
    nblocks = length // 4
    h1 = 0
    c1 = 0xcc9e2d51
    c2 = 0x1b873593
    
    for block_start in range(0, nblocks * 4, 4):
        k1 = struct.unpack('<I', key[block_start:block_start+4])[0]
        k1 = (k1 * c1) & 0xFFFFFFFF
        k1 = ((k1 << 15) | (k1 >> 17)) & 0xFFFFFFFF
        k1 = (k1 * c2) & 0xFFFFFFFF
        h1 ^= k1
        h1 = ((h1 << 13) | (h1 >> 19)) & 0xFFFFFFFF
        h1 = (h1 * 5 + 0xe6546b64) & 0xFFFFFFFF
        
    tail = key[nblocks * 4:]
    k1 = 0
    if len(tail) >= 3: k1 ^= tail[2] << 16
    if len(tail) >= 2: k1 ^= tail[1] << 8
    if len(tail) >= 1:
        k1 ^= tail[0]
        k1 = (k1 * c1) & 0xFFFFFFFF
        k1 = ((k1 << 15) | (k1 >> 17)) & 0xFFFFFFFF
        k1 = (k1 * c2) & 0xFFFFFFFF
        h1 ^= k1
        
    h1 ^= length
    h1 ^= (h1 >> 16)
    h1 = (h1 * 0x85ebca6b) & 0xFFFFFFFF
    h1 ^= (h1 >> 13)
    h1 = (h1 * 0xc2b2ae35) & 0xFFFFFFFF
    h1 ^= (h1 >> 16)
    return str(h1) # Returns exact 32-bit unsigned string

def main():
    if len(sys.argv) < 5:
        print("Usage: python3 save_embedding.py <query|document> <querydoc_filename> <model_name> <tag>")
        sys.exit(1)
        
    prefix = sys.argv[1]       # "query" or "document"
    querydoc_filename = sys.argv[2] # The filename containing the query text
    model_name = sys.argv[3].replace("/", "-")
    tag = sys.argv[4]
    
    # Read the binary content from the specified filename for hash computation
    with open(querydoc_filename, 'rb') as f:
        querydoc_content = f.read()
        ## print(f"querydoc_content={querydoc_content}")  # Debugging line

    # Extract floating-point array from standard input stream
    raw_json = sys.stdin.read()
    data = json.loads(raw_json)
    embedding = data['embeddings'][0] if 'embeddings' in data else data['embedding']
    
    # Formulate file metadata naming metrics
    mm3 = murmur3_32_unsigned(querydoc_content)
    # Format a "file slug" using base32hex of the hash, omit any trailing '='...
    file_slug = base64.b32hexencode(int(mm3).to_bytes(4, byteorder='big')).decode('utf-8').rstrip('=')
    tag_suffix = "" if tag == "latest" else f"_{tag}"
    filename = f"{prefix}-{file_slug}.{model_name}{tag_suffix}.dat"
    
    # Save to <current_dir>/data/<filename> for later retrieval and similarity computation
    os.makedirs("data", exist_ok=True)
    # Save directly to disk as uncompressed IEEE-754 32-bit binary floats ('f')
    with open(f"data/{filename}", 'wb') as f:
        f.write(struct.pack(f'{len(embedding)}f', *embedding))
    print(f"data/{filename}")

if __name__ == "__main__":
    main()
