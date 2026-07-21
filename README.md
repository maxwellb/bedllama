# bed&#8205;_llama_

Some tools to assist embedding documents, querying them, and calculating 
similarity ranking.

Uses the Ollama-compatible endpoint `/v1/embeddings` located by __OLLAMA_HOST__ if set. If not
specified, __OLLAMA_HOST__ defaults to `http://localhost:11434`.


| | | <toc/> 
| -- | -- | --
| | [Saving embedding arrays](#saving-embedding-arrays)
| | [Computing similarity](#computing-similarity)
| | 

## Saving Embedding Arrays

Pass the query or document to _embeddle.sh_ via stdin or an argument.
The output is the filename containing the embedding array data.

The filename containes a hash of the query or document text.

Examples:

```bash

$ ./embeddle.sh "Hello world"
data/query-LM8LE30.snowflake-arctic-embed2_568m.dat

$ ./embeddle.sh document "Hello world"
data/document-LM8LE30.snowflake-arctic-embed2_568m.dat

$ ./embeddle.sh query "Hello world"
data/query-LM8LE30.snowflake-arctic-embed2_568m.dat

$ echo -n "Hello world" | ./embeddle.sh
data/query-LM8LE30.snowflake-arctic-embed2_568m.dat

```

Mind any trailing newline characters in the query or document text, as they will affect the hash.

```bash
$ echo "Hello world" | ./embeddle.sh
data/query-PIHUD4O.snowflake-arctic-embed2_568m.dat

$ ./embeddle.sh <<<"Hello world"
data/query-PIHUD4O.snowflake-arctic-embed2_568m.dat

```

The embedding type **query** or **document** is specified as the first argument to _embeddle.sh_.

If the type is omitted, it defaults to **query**.

## Computing Similarity

Save embedding arrays in the `data` directory, then run:

```bash
$ ./embeddle.sh calc
```

### Example scenario

At the top of _embeddle.sh_, when the variable **SAVE_QUERYDOCS** is set (non-empty), the script will save
the query or document text in the _data/querydocs_ directory.

```bash
$ random_wiki() {
  curl -sL "https://en.wikipedia.org/api/rest_v1/page/random/summary" \
    | jq -r 'if .title then "Title: \(.title)\nSummary HTML: \(.extract_html)" else empty end' 2>/dev/null
}

$ random_wiki | ./embeddle.sh document
data/document-CPO4OIO.snowflake-arctic-embed2_568m.dat

$ random_wiki | ./embeddle.sh document
data/document-J903D0G.snowflake-arctic-embed2_568m.dat

$ random_wiki | ./embeddle.sh document
data/document-OD0VR3G.snowflake-arctic-embed2_568m.dat

$ random_wiki | ./embeddle.sh document
embeddle: refusing to embed empty input (upstream produced no data)

$ random_wiki | ./embeddle.sh document
data/document-AEFBM1O.snowflake-arctic-embed2_568m.dat

$ random_wiki | ./embeddle.sh document
data/document-VUBN52O.snowflake-arctic-embed2_568m.dat

$ random_wiki | ./embeddle.sh document
data/document-9GOBL00.snowflake-arctic-embed2_568m.dat


$ ./embeddle.sh "Where should I go this summer?"
data/query-V8OJRF8.snowflake-arctic-embed2_568m.dat

$ ./embeddle.sh "Who is a very accomplished person?"
data/query-683870G.snowflake-arctic-embed2_568m.dat

$ ls data/querydocs/*
data/querydocs/document-9GOBL00  data/querydocs/document-OD0VR3G
data/querydocs/document-AEFBM1O  data/querydocs/document-VUBN52O
data/querydocs/document-CPO4OIO  data/querydocs/query-683870G
data/querydocs/document-J903D0G  data/querydocs/query-V8OJRF8

$ ls data/*.dat
data/document-9GOBL00.snowflake-arctic-embed2_568m.dat
data/document-AEFBM1O.snowflake-arctic-embed2_568m.dat
data/document-CPO4OIO.snowflake-arctic-embed2_568m.dat
data/document-J903D0G.snowflake-arctic-embed2_568m.dat
data/document-OD0VR3G.snowflake-arctic-embed2_568m.dat
data/document-VUBN52O.snowflake-arctic-embed2_568m.dat
data/query-683870G.snowflake-arctic-embed2_568m.dat
data/query-V8OJRF8.snowflake-arctic-embed2_568m.dat

```


Then run the similarity calculation:

```bash
$ ./embeddle.sh calc
document\query     683870G     V8OJRF8
9GOBL00             0.2145     -0.0226
OD0VR3G             0.1021     -0.0227
VUBN52O             0.0938      0.0288
CPO4OIO             0.0739     -0.0123
AEFBM1O             0.0413     -0.0527
J903D0G             0.0248      0.0329

Archived the 'data' directory as data_1784666354.
$

```

This example doesn't score very high, but from the results, you would expect:


- The query "_Who is a very accomplished person?_" (`683870G`) is most similar to the
  document with slug `9GOBL00`.

- The query "_Where should I go this summer?_" (`V8OJRF8`) is most similar to the
  document with slug `J903D0G`.

Let's check:

```bash
$ cat data_1784666354/querydocs/query-683870G <(echo -e "\n") data_1784666354/querydocs/docum
ent-9GOBL00 
Who is a very accomplished person?

Title: Sam Steward
Summary HTML: <p><b>Sam Steward</b> was a British boxer who was British lightweight championbetween 1928 and 1929.</p>

$ cat data_1784666354/querydocs/query-V8OJRF8 <(echo -e "\n") data_1784666354/querydocs/document-J903D0G 
Where should I go this summer?

Title: Dendrophidion apharocybe
Summary HTML: <p><i><b>Dendrophidion apharocybe</b></i> is a species of non-venomous snake in the family Colubridae. The species is found in Costa Rica, Honduras, Nicaragua, and Panama.</p>

$ cd data_1784666354/querydocs && grep ^ query-* && grep HTML: document-*
query-683870G:Who is a very accomplished person?
query-V8OJRF8:Where should I go this summer?
document-9GOBL00:Summary HTML: <p><b>Sam Steward</b> was a British boxer...
document-AEFBM1O:Summary HTML: <p>The <b>Benetton B188</b> is a Formula One...
document-CPO4OIO:Summary HTML: <p><b>Ioan Petru Culianu</b> or <b>Couliano</b> was a Romanian historian...
document-J903D0G:Summary HTML: <p><i><b>Dendrophidion apharocybe</b></i> is a species of non-venomous snake...
document-OD0VR3G:Summary HTML: <p><i><b>Mahaan</b></i> (<abbr>transl.</abbr> Great) is a 1983 Hindi-language action thriller film...
document-VUBN52O:Summary HTML: <p><b>SB-431542</b> is a drug candidate developed by GlaxoSmithKline (GSK)...
```

I don't necessarily want to go somewhere just for the snakes, but the ranking did find a document mentioning a person, and a document mentioning a place, which is what the queries were about.

