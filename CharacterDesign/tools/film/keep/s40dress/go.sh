cd /tmp/s40dress; G=/path/to/CharacterDesign/garments
./bl.sh $G/cardigan/s40dress/bodice.py -- $G/cardigan/s40.blend b1.blend | grep "Q [gs]\|rror\|line"; ./bl.sh $G/cardigan/s40dress/dress.py -- b1.blend d1.blend | grep "Q\|rror\|line"
