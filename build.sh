#!/bin/sh
# Builds SfBlocks.jar with javac (JDK 21 or newer) against the jars of a Paper server.
#   PAPER_DIR  the Paper server folder, run once so that libraries/ holds the Paper API
#   SLIMEFUN   the Slimefun jar
#   GEYSER     the Geyser-Spigot jar
set -e
cd "$(dirname "$0")"
: "${PAPER_DIR:?set PAPER_DIR to the Paper server folder}"
: "${SLIMEFUN:?set SLIMEFUN to the Slimefun jar}"
: "${GEYSER:?set GEYSER to the Geyser-Spigot jar}"
JAVAC=${JAVAC:-javac}
JAR=${JAR:-jar}
rm -rf out && mkdir -p out/stubs out/classes
"$JAVAC" --release 21 -d out/stubs stubs/org/jetbrains/annotations/*.java
CP=$(find "$PAPER_DIR/libraries" -name '*.jar' | tr '\n' ':')$SLIMEFUN:$GEYSER:out/stubs
"$JAVAC" --release 21 -nowarn -cp "$CP" -d out/classes src/sfblocks/*.java
cp src/plugin.yml src/config.yml guide.txt out/classes/
cp -r src/lang out/classes/
rm -f SfBlocks.jar
"$JAR" cf SfBlocks.jar -C out/classes .
echo "built SfBlocks.jar"
