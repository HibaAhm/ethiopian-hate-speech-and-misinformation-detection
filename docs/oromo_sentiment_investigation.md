# Afaan Oromoo sentiment investigation

This note identifies the shared validation/test texts and the test texts that carry more than one sentiment label. No row was deleted, relabeled, or rewritten.

Source files:

- `data/raw/huggingface/afrisenti-orm/validation.tsv`
- `data/raw/huggingface/afrisenti-orm/test.tsv`

A record id is `afrisenti-orm:{split}:{index}`. `index` is the zero-based data-row position after the header. The same text is grouped by the SHA-256 of the stripped tweet. The tweet text is not copied into this report.

## Shared validation and test texts

There are 185 distinct texts in both validation and test. They occupy 185 validation rows and 186 test rows. One text has two test rows, `afrisenti-orm:test:1568` and `afrisenti-orm:test:1569`, both labeled `negative`, while `afrisenti-orm:validation:249` is `positive`.

Label relation across the 185 texts:

| Validation label | Test label | Texts |
| --- | --- | ---: |
| neutral | neutral | 35 |
| negative | negative | 20 |
| positive | positive | 15 |
| negative | neutral | 34 |
| positive | neutral | 31 |
| positive | negative | 18 |
| neutral | negative | 14 |
| negative | positive | 12 |
| neutral | positive | 5 |
| positive | negative, negative | 1 |

Seventy texts have the same single label in both splits. One hundred fifteen have a different label in test from the label in validation. The original labels were left as published. The validation label was not copied onto the test row.

| Text SHA-256 | Validation record | Validation label | Test records | Test labels |
| --- | --- | --- | --- | --- |
| `ffab9cdca53d4625b4c8747a9421f0e162618314b2feb8ab3b6e5e5b30f15b93` | `afrisenti-orm:validation:0` | neutral | `afrisenti-orm:test:1781` | neutral |
| `b410b6844eb538d080e0cc5a117aa3214f0c43608494f7496fed6b3401e9fbb8` | `afrisenti-orm:validation:2` | positive | `afrisenti-orm:test:1521` | neutral |
| `7763e718225493ff19a3dd8be3df593463a0e6897f1b31b4f20ca4d3a45de1a5` | `afrisenti-orm:validation:6` | negative | `afrisenti-orm:test:1496` | negative |
| `de23d410560b0eb88f0b738705abe8a92a7aca583b9b3248432330456539bd6a` | `afrisenti-orm:validation:8` | positive | `afrisenti-orm:test:1911` | negative |
| `88b7bbcb021851e2083e666e16a7dbd7c9388df980e8d0c926b078950e15e7ae` | `afrisenti-orm:validation:10` | positive | `afrisenti-orm:test:1935` | neutral |
| `8030f07fb3b7cd439ced7ed2af0c8e4c5f61ca1531f6ff02a6ff0cc0790e0454` | `afrisenti-orm:validation:11` | negative | `afrisenti-orm:test:1809` | neutral |
| `4df44103491ca81fd62f7763a26f55e12054c7566f3a1c58f6fb2336139c7933` | `afrisenti-orm:validation:14` | neutral | `afrisenti-orm:test:1523` | neutral |
| `6141d9719fa0196a2898349dfb9eb3cfbce0d7fef18c95c3a84daacf4918b1e4` | `afrisenti-orm:validation:20` | negative | `afrisenti-orm:test:1763` | positive |
| `878d855e7be850a2694d02df175087f6fc6c35761aa6dfb139da8fd658b02da4` | `afrisenti-orm:validation:21` | neutral | `afrisenti-orm:test:1504` | neutral |
| `5b531fdc64c457d2da4fece0ef7dfca4d0512b753fc924776a7606489dfcc911` | `afrisenti-orm:validation:23` | negative | `afrisenti-orm:test:2010` | neutral |
| `b6941faf3d2aaa241705c75b5a5b5eae199f774335207a481d57221389f1593f` | `afrisenti-orm:validation:24` | negative | `afrisenti-orm:test:1705` | positive |
| `fb8d1fbeaa3162126306ff28da5df9c5328f38c24a7068632830868afea9e9a9` | `afrisenti-orm:validation:25` | negative | `afrisenti-orm:test:1792` | neutral |
| `7b17c636bba72af88da310fbfa2f397963ab32769cdd595119b00127f285e0e8` | `afrisenti-orm:validation:27` | positive | `afrisenti-orm:test:1499` | neutral |
| `df660eb1090c510af61fcb2d6a4854da4fee9696a6ff5caad2e4dc4e4f265ad1` | `afrisenti-orm:validation:31` | negative | `afrisenti-orm:test:2047` | positive |
| `0e0c6472816b476ab31efe1537edce7166e7f38b5739461446ab130a27056707` | `afrisenti-orm:validation:32` | neutral | `afrisenti-orm:test:2081` | neutral |
| `e66cbd9a068045279c9448bcc772a9cdf5b2ea4e4ec77af751780b60c85372b0` | `afrisenti-orm:validation:33` | positive | `afrisenti-orm:test:1575` | neutral |
| `f4a063dd75419e56d8af33d7fb434d304463dcb11d532de52c8ef2aba805a4aa` | `afrisenti-orm:validation:35` | positive | `afrisenti-orm:test:2069` | negative |
| `9476f6420d3ea628339ef7c2aa863e9cc75a16bdeb8d7c0ce04e7b91da8df6a2` | `afrisenti-orm:validation:36` | negative | `afrisenti-orm:test:1948` | neutral |
| `daf807f4743623030212fb434336dfeb755e52d61963105a629585ef174e2e13` | `afrisenti-orm:validation:38` | neutral | `afrisenti-orm:test:1703` | positive |
| `6a7cb1079d12da93ef6ae52a0cb9dbf6614b89bdd5687954104131803f2c56f4` | `afrisenti-orm:validation:42` | negative | `afrisenti-orm:test:1861` | negative |
| `055caa5baf0a928d156a6ed963b0bafa745a154f6269169713ae4574cdea6ba3` | `afrisenti-orm:validation:43` | neutral | `afrisenti-orm:test:1485` | neutral |
| `ddc5010739db3612bb8515d3f71f352b857e8488311a7753b8e0ae25aef3c4ca` | `afrisenti-orm:validation:45` | positive | `afrisenti-orm:test:1904` | neutral |
| `3548c077f989e860092e2d885e07b13b255d17a7962977950d91fe9afc4ba4c3` | `afrisenti-orm:validation:46` | positive | `afrisenti-orm:test:1827` | neutral |
| `07b9442a9f01f25f55309796ef04a974f2f70459bc3fbe9c9ac874580640e9d5` | `afrisenti-orm:validation:48` | negative | `afrisenti-orm:test:1528` | positive |
| `adc66ecc1d8efc3957e6b00e1971768c05e5474f2a61ce4f0000e6aec9825b34` | `afrisenti-orm:validation:49` | negative | `afrisenti-orm:test:1962` | neutral |
| `05031ba0edda45d597f862ea7f9915235c4bf4867e63f64e86c02d899f91acf7` | `afrisenti-orm:validation:50` | positive | `afrisenti-orm:test:1838` | neutral |
| `c69242ae67d5eca5dce360b0ce9858f8c99e78cb86a7a8d234eb4c38f2f0a281` | `afrisenti-orm:validation:52` | negative | `afrisenti-orm:test:2026` | negative |
| `2267bd59c1c755cd87289ed6d8312efc18e6d66c4f045ccf52da22da63e11800` | `afrisenti-orm:validation:57` | neutral | `afrisenti-orm:test:1844` | neutral |
| `86f75a593d8721a16500f4aad5257e4654482c69b9d4fa709105dd4f9a530812` | `afrisenti-orm:validation:58` | positive | `afrisenti-orm:test:1708` | neutral |
| `c13961ae79bf6f244e5e1a0e093a44e6db6d3778ed554f2d03dc6535abd1a1b8` | `afrisenti-orm:validation:61` | positive | `afrisenti-orm:test:1540` | negative |
| `420aad156c1e733488d81bee26990c24fc6829d06535ad147f8a54a3d655a11c` | `afrisenti-orm:validation:63` | neutral | `afrisenti-orm:test:1821` | neutral |
| `5378c0e81d53958a338006d871aadfd2a0510f762cbceedc9dc8ffe991c75a93` | `afrisenti-orm:validation:64` | negative | `afrisenti-orm:test:2066` | neutral |
| `fa664f886514e29749f25476ebc38599558a295c65b832c4e87ca74a8c294090` | `afrisenti-orm:validation:66` | neutral | `afrisenti-orm:test:1631` | negative |
| `3243c20680dfa26b8de0b350a329d108b15342364cd97f8f74195eb2e7b2cd7c` | `afrisenti-orm:validation:67` | positive | `afrisenti-orm:test:1554` | neutral |
| `de36764178b3b0543be09b4eaf8e8b6b06e08e5ff82b8e2809b230551ab7e4a8` | `afrisenti-orm:validation:68` | negative | `afrisenti-orm:test:1955` | neutral |
| `4573fbfcbe3affe5f5edde0f6ffca0dc4b000bdaa8f791a5635fb1ecca2ac53b` | `afrisenti-orm:validation:70` | negative | `afrisenti-orm:test:1722` | neutral |
| `56e8cea3a263d557eb2c6b6431d52f52e1169a1803949230f157e99b8afaa505` | `afrisenti-orm:validation:72` | positive | `afrisenti-orm:test:1900` | neutral |
| `a6587fdeb6d3d094c878974af25b48f4570692591ad455009b19a6f72760c270` | `afrisenti-orm:validation:76` | positive | `afrisenti-orm:test:1937` | positive |
| `b6098b9558474ac61f6cda1af857328f7bd04b2527fbdf83c591bf1b934d2234` | `afrisenti-orm:validation:80` | neutral | `afrisenti-orm:test:1647` | negative |
| `c8d05dde9f380a3b9a9568800694da6cce670bb145bdde9e45d1f577fce221a8` | `afrisenti-orm:validation:81` | positive | `afrisenti-orm:test:1625` | negative |
| `b40a547f4a05dc6f7adb096a67f90f828e37a9b152e6c4ac700aa5fa328b0a86` | `afrisenti-orm:validation:85` | positive | `afrisenti-orm:test:1796` | neutral |
| `f2c331ef5ffa80e651eef084c77788a3399b81fd583c17622049163c66324e38` | `afrisenti-orm:validation:86` | negative | `afrisenti-orm:test:1534` | positive |
| `b22acb600b704a8b9116df7eaa94d9749ae273a2da03bdba20cb9f29539c02d3` | `afrisenti-orm:validation:88` | positive | `afrisenti-orm:test:2018` | negative |
| `c0825e94cd1a772f2fc0e6abd2535dcfd53107b5e3a137575164949e2c73f961` | `afrisenti-orm:validation:91` | positive | `afrisenti-orm:test:1566` | positive |
| `e7d8366137c22444a740c2e86b4ea651f37852ac821f1e3c8acef5de80d063bd` | `afrisenti-orm:validation:95` | negative | `afrisenti-orm:test:1474` | negative |
| `718f4e38bf90da8ea992800cb6f1d4166fd17abd80ddd0119961014810e4f676` | `afrisenti-orm:validation:96` | negative | `afrisenti-orm:test:1926` | negative |
| `9b09955f8727cb8bedf21070351f058957433f2188a343f674fa329e99af4885` | `afrisenti-orm:validation:98` | negative | `afrisenti-orm:test:1592` | neutral |
| `7a85c0aae154f42d2089f3175852450509d1775696ad508d91d0ff7e2abd4a61` | `afrisenti-orm:validation:99` | negative | `afrisenti-orm:test:1653` | neutral |
| `86a364ae85750e93c9af5a69d3500b9dfe54cd2c2aa6b4ba45c1da979d9d099d` | `afrisenti-orm:validation:100` | negative | `afrisenti-orm:test:1694` | negative |
| `db91175a43f9c5af4b52ff34da0acdec1fa8d35bd9d4374ae9075b3088384312` | `afrisenti-orm:validation:102` | neutral | `afrisenti-orm:test:2045` | neutral |
| `75efb5a9d08115d9177fa876eebc0e448ab8e3498454e25c56405afb9c0b1451` | `afrisenti-orm:validation:103` | negative | `afrisenti-orm:test:1928` | positive |
| `833e35f283d33408073f993f9bf68f79ce278976bac7259390af507a186dd3b6` | `afrisenti-orm:validation:106` | positive | `afrisenti-orm:test:1774` | positive |
| `21d8270b0684388b17e43f0042196bfba8b034f364b9fbc2b74408904e891997` | `afrisenti-orm:validation:110` | positive | `afrisenti-orm:test:1657` | neutral |
| `26543f6196b640a3de0231531c69f96a192dc1fc6542c26ee824d046b1cc1c6e` | `afrisenti-orm:validation:113` | neutral | `afrisenti-orm:test:1944` | neutral |
| `9a866830d4fd9a03aa84ba8d83b4259c59a48eefdae58bf4cdf8962be69ef766` | `afrisenti-orm:validation:115` | positive | `afrisenti-orm:test:1506` | neutral |
| `ca461c454b067c03fad1216e2403cd68b39a2d5148d398c948556d64d62f6618` | `afrisenti-orm:validation:116` | positive | `afrisenti-orm:test:1775` | neutral |
| `28b64d65a076e4adfe8e3e6f5ea9ff89fb8a299f8dd2476e82fe333f513f2292` | `afrisenti-orm:validation:119` | positive | `afrisenti-orm:test:2056` | negative |
| `dd9f86c443d624689c7f51453ea6b15cf65ba617cdb53497a756b4b344471e42` | `afrisenti-orm:validation:122` | neutral | `afrisenti-orm:test:1623` | neutral |
| `0d16a483271101f4b9845f2e5e027b1654f1bb99a98b85bab8bbd5089c4ca3a0` | `afrisenti-orm:validation:124` | neutral | `afrisenti-orm:test:2057` | neutral |
| `1112293af94d26305b66337d687fcf3439c30c1e840b0af74dc76677a6e10883` | `afrisenti-orm:validation:127` | negative | `afrisenti-orm:test:1543` | positive |
| `ffb91d9fcf8fa9225b8843c0ea3b37a8d4e5b0646031c43e3a2d98c287eed37a` | `afrisenti-orm:validation:129` | neutral | `afrisenti-orm:test:340` | neutral |
| `290844a3ab4e107a7db255eeba26715623f1475e62950c69347893c8628c93fd` | `afrisenti-orm:validation:130` | positive | `afrisenti-orm:test:1953` | neutral |
| `8c3e57ad8dfc5cd88fd7542e88c1b9b059ddefecf9175dcb1ff8226bc75ed5ac` | `afrisenti-orm:validation:131` | negative | `afrisenti-orm:test:1498` | negative |
| `8ebc16b46ce1f9727515d07627e581a0f1e8135fb635d2794aadd5d777f1b1e7` | `afrisenti-orm:validation:134` | positive | `afrisenti-orm:test:384` | positive |
| `4994b9171ffe6f45895f0d2eef5357ef6647030bc3db0eba1bf8840c03e4d94c` | `afrisenti-orm:validation:135` | neutral | `afrisenti-orm:test:1691` | negative |
| `58e41a99cda12c7224d9dbc49059f0ac621d896484c1e9d094a54d9857b10a2a` | `afrisenti-orm:validation:136` | negative | `afrisenti-orm:test:1580` | neutral |
| `eef2d037736d9a6ecbf03626b79a5aa17cdcec8af137589263c3fa4c2d30bbe8` | `afrisenti-orm:validation:138` | negative | `afrisenti-orm:test:1945` | positive |
| `3f5d02469d3ad3ed43b92e96f16dc036743de2ad07a9152ba8eb8da5217a7fc4` | `afrisenti-orm:validation:139` | negative | `afrisenti-orm:test:1990` | negative |
| `32d86678cdfffcc781eed6946dc5eb81fe2d222038bb0fd58aa96bfc02e1a1cf` | `afrisenti-orm:validation:140` | negative | `afrisenti-orm:test:1489` | neutral |
| `d8b431e84c1a7abeee37539c0e4be6950241c3c4794eeeebe5bbfedf5f757777` | `afrisenti-orm:validation:141` | neutral | `afrisenti-orm:test:1902` | neutral |
| `5bfb395beb50f898c8649ffe8a3e168ea46e180a77bd098c135cc5da80b157ed` | `afrisenti-orm:validation:145` | negative | `afrisenti-orm:test:2030` | neutral |
| `fdf0ba5df6bbf5b4803ac55cfa279c6661f5e45efef8863a87b4ab348f19df49` | `afrisenti-orm:validation:147` | neutral | `afrisenti-orm:test:1533` | neutral |
| `fac5b24834d4a84998d669347678c8ab4e5f3cd78d59488ad4bee57690297c52` | `afrisenti-orm:validation:148` | positive | `afrisenti-orm:test:1480` | negative |
| `ecc6be09551feb0aeb6af2d4acad4c2a81bd59573490353eb58b683d22033a4d` | `afrisenti-orm:validation:150` | negative | `afrisenti-orm:test:1475` | negative |
| `83fca205048c934ba10990c99f51697493500104060d56095b30d60745156fdb` | `afrisenti-orm:validation:151` | neutral | `afrisenti-orm:test:1825` | negative |
| `1424ff32befc572272241259676228ba8afd476e3d9dd8aa90e03cfef73f13b2` | `afrisenti-orm:validation:154` | negative | `afrisenti-orm:test:1689` | negative |
| `a679befd6b305e3d69a71d35d4721a87e4697e0d18384617b82706281e6fd7da` | `afrisenti-orm:validation:155` | positive | `afrisenti-orm:test:1591` | negative |
| `c6f4c552475c8a2fd07280d4ed7cd933356d081536770c6a353249d4a9dcbd38` | `afrisenti-orm:validation:156` | positive | `afrisenti-orm:test:1522` | positive |
| `09070e5b78156ddcdf1fc932dc23d2ee2de6a799257aa82f63fa811ff1636e22` | `afrisenti-orm:validation:157` | negative | `afrisenti-orm:test:2051` | neutral |
| `ef886968f56f5ef30655373b06b638396d3a2d743299752bf5bae992ee644e3d` | `afrisenti-orm:validation:163` | positive | `afrisenti-orm:test:1997` | neutral |
| `219af3ccce4ff33a0cb820b452c2809e22ac0737ebfc2ced5c90bf8c55546b76` | `afrisenti-orm:validation:164` | neutral | `afrisenti-orm:test:1780` | neutral |
| `4ba175666a58fce6ce09538b1c49cec7aa8a789983d4b597a41dc714677c5168` | `afrisenti-orm:validation:165` | negative | `afrisenti-orm:test:1841` | neutral |
| `3d782f6c8e45e938d10d934d52b49dbc29dbe626117b59ce254bb6dccbc8e08c` | `afrisenti-orm:validation:169` | neutral | `afrisenti-orm:test:1720` | neutral |
| `dab0d965981d518fb27e62909a272b25e179e8546cc80c1bc07eb639a2f78480` | `afrisenti-orm:validation:170` | negative | `afrisenti-orm:test:1742` | neutral |
| `5747f945d5f01028eeadcd556e2b9cafb6dd8b03aa1ce05b60a4ea356a756c2f` | `afrisenti-orm:validation:174` | negative | `afrisenti-orm:test:1816` | negative |
| `a649a51ac602c04e6fd9c8740ee754371d896a41c1345e3a076df4b64d51faa9` | `afrisenti-orm:validation:179` | negative | `afrisenti-orm:test:1829` | neutral |
| `74481f1ca63f3dc4037baa4dd97a5d0daebcf0042ffa344455e7eb25b11919d0` | `afrisenti-orm:validation:183` | neutral | `afrisenti-orm:test:1761` | positive |
| `4dfbfd62be08d779afd79c8a4f56c67565df19200807dcb1187439746158f581` | `afrisenti-orm:validation:184` | positive | `afrisenti-orm:test:1895` | negative |
| `76871b2424268a35d2d43cf1e85da65b8d4afcdf3eb03d4f651a0c9b35486388` | `afrisenti-orm:validation:185` | neutral | `afrisenti-orm:test:1797` | neutral |
| `0999a1d3ad76875317e07348a7ef18d5e75d1ca10020c533d2ce33db88dbca83` | `afrisenti-orm:validation:186` | negative | `afrisenti-orm:test:1784` | negative |
| `23a9246fb51a961ede1540955a78898de3ee71a86dfe8cbf2145c663dfd0c9eb` | `afrisenti-orm:validation:187` | positive | `afrisenti-orm:test:1806` | neutral |
| `499eca5f2470f096bdf378d04eb011f45c3fd97108c4fb42caaa8aac615d100b` | `afrisenti-orm:validation:191` | positive | `afrisenti-orm:test:2095` | positive |
| `8007d59d70e5fc3d3a0526a10fd5eda18d975cdc73741b340ebb5404085e0ef4` | `afrisenti-orm:validation:195` | negative | `afrisenti-orm:test:1593` | negative |
| `90413fe81855361729544592c0120e7057fa005d625e28e6f0e708a9c7f29a33` | `afrisenti-orm:validation:199` | positive | `afrisenti-orm:test:1785` | negative |
| `983ca1af1295411be9f3c65c8cad9d48b29f9b8cc0d33e5fdc57e0858e4c39c6` | `afrisenti-orm:validation:203` | negative | `afrisenti-orm:test:2013` | neutral |
| `b699ba73c260692846088d8bf4573f0306d5b59033fc693c31f868bfafb245ce` | `afrisenti-orm:validation:204` | negative | `afrisenti-orm:test:1645` | neutral |
| `434d53d563e5d17dca5c1182fa3a522c63ebda1d2aa4f63e0eca73a43aa1f5ba` | `afrisenti-orm:validation:205` | neutral | `afrisenti-orm:test:1877` | neutral |
| `b2c7ced527a2bd9e33ccf45df089470aca24aa3af13c456bd4a1ca6dcbd5c829` | `afrisenti-orm:validation:207` | positive | `afrisenti-orm:test:2012` | negative |
| `b08178ede6c260e34870e7c795f6952a0bcdac1dfbe31d3e0023b8de4d9f25bb` | `afrisenti-orm:validation:209` | positive | `afrisenti-orm:test:1981` | positive |
| `0acca0eeeb577a0b0d1726693915dab6a019d27d1d382e5ec27951c236495256` | `afrisenti-orm:validation:210` | negative | `afrisenti-orm:test:1587` | neutral |
| `9572fc80393c6dac9e50bdf8fcf15406de1ab192715d39ad144dbe7d8ceafe83` | `afrisenti-orm:validation:211` | positive | `afrisenti-orm:test:1618` | neutral |
| `5de131cc103f7c73446c8c9a07d656272567df27b43770952f991f9ece51323c` | `afrisenti-orm:validation:212` | negative | `afrisenti-orm:test:1497` | negative |
| `58e0b312385e618c2d48ffb16d36b0f5e59f7f957c4e4c923a08848447661f18` | `afrisenti-orm:validation:213` | positive | `afrisenti-orm:test:1704` | neutral |
| `efc4bceedb4569da179d05280fee909befb85182f32734f64b2caf5178c1be32` | `afrisenti-orm:validation:214` | neutral | `afrisenti-orm:test:1714` | negative |
| `545549f06ae80706aa0f09d9e3ded93c6367b0f07406f080e878afbc8c4e2748` | `afrisenti-orm:validation:215` | neutral | `afrisenti-orm:test:1971` | negative |
| `825f778ae4130468e0766175fd190a6fcf2e39c8c68dee2fa7ed3fb79cb6528f` | `afrisenti-orm:validation:216` | negative | `afrisenti-orm:test:1611` | neutral |
| `a672c77165b6acfa595c3f2c192d1b64d9a74c8d2aafbdcca9d3ff32d4d99110` | `afrisenti-orm:validation:218` | positive | `afrisenti-orm:test:1941` | positive |
| `2cb26900bddff46ff282f60b0c8b78663a1eea0a7e77d1ed3dd5320a4f4a6030` | `afrisenti-orm:validation:219` | negative | `afrisenti-orm:test:1828` | neutral |
| `8d27decc18222588360385d5b3be1d7f7e77892fb0d3f1919f4309571c8330a6` | `afrisenti-orm:validation:221` | negative | `afrisenti-orm:test:1826` | negative |
| `73166697f0956da7f3b3edbdfc4fed5142cc9c34cd5764b9afca25df43384556` | `afrisenti-orm:validation:222` | positive | `afrisenti-orm:test:1949` | neutral |
| `d6ec061b98e719760881a9bc44418b3215cf6ce21bfd098534343521a5b67090` | `afrisenti-orm:validation:223` | negative | `afrisenti-orm:test:1992` | positive |
| `8e19a987e6dbce7114a77a17243ce31253f2a9e587e50d6bf5d2a18cc8f59f11` | `afrisenti-orm:validation:227` | positive | `afrisenti-orm:test:1995` | neutral |
| `ffdc3273236a05e342e5b18da22b7f6decd68d98f3f48cf562466011c22a62c3` | `afrisenti-orm:validation:228` | positive | `afrisenti-orm:test:1982` | negative |
| `fef9ae578e884538d2028ef45f694457dd7f34852516bb9898d32eb63612e44b` | `afrisenti-orm:validation:229` | positive | `afrisenti-orm:test:1924` | positive |
| `699c5d2c19c53b4f48b88baa48ce419224e781f81e8bcfe512ee2cfe275dfad5` | `afrisenti-orm:validation:230` | negative | `afrisenti-orm:test:1768` | negative |
| `22b821a0613ad32a33f74f588c5f5c02e78170e5601e0f656838112607e4d26d` | `afrisenti-orm:validation:234` | positive | `afrisenti-orm:test:1747` | neutral |
| `f4be70133ed233ba8cdc437988188dd7a392bdc50ce4df5d48081fb0df33ecdf` | `afrisenti-orm:validation:241` | neutral | `afrisenti-orm:test:2076` | positive |
| `7c3a29eb79cfe1f8e3f26516fe2f04e93dbef1131f7dc7ded9fb4e03087ed5fb` | `afrisenti-orm:validation:246` | positive | `afrisenti-orm:test:1908` | positive |
| `5ac4573c86d00b53f368a097578b5fb7daf8af7bc7793c8ae8c671e72b62f641` | `afrisenti-orm:validation:248` | neutral | `afrisenti-orm:test:1602` | neutral |
| `49f27e6c89fd67b0ac3bf26f0692d79daa17df6c5836fc6576426fa741ecc290` | `afrisenti-orm:validation:249` | positive | `afrisenti-orm:test:1568, afrisenti-orm:test:1569` | negative, negative |
| `f938fe762b15ebe89b19a02168129af5fddaf95dd824c2734039d29c335c3ddb` | `afrisenti-orm:validation:251` | positive | `afrisenti-orm:test:1978` | neutral |
| `750bc10ed193c44b20ed7ed524c4ada7ec00bbfcca63a86fd551bf428f8166b9` | `afrisenti-orm:validation:252` | positive | `afrisenti-orm:test:1588` | positive |
| `9bfce8210321a26af844672fde01a85afbe1c8ee7e4335bf36ad03a58f9ec414` | `afrisenti-orm:validation:254` | neutral | `afrisenti-orm:test:1868` | negative |
| `4d3f2acb4e840f381b2483ec7696c8321fdcfae53935e62c982a6ad0ad3a1cc8` | `afrisenti-orm:validation:256` | negative | `afrisenti-orm:test:1563` | neutral |
| `3cd8f1203b92fa3a1682bcac50d4b09a6e02ba0e6b9ea4c82a2de7cc79562266` | `afrisenti-orm:validation:259` | neutral | `afrisenti-orm:test:2044` | neutral |
| `38a4c8fbffb3b96f3f9d189361a6d3027abaede42afe37f9a321c78afff5c904` | `afrisenti-orm:validation:261` | neutral | `afrisenti-orm:test:1674` | negative |
| `aa88e5febfa4cf2f5c59ed8f0536820e1347da2b82ab767d50968348e8bbfc47` | `afrisenti-orm:validation:263` | positive | `afrisenti-orm:test:1964` | neutral |
| `d7742ed6b6b329e29d4bb9f4969529724000b54fc105a57ca14e5c516804465d` | `afrisenti-orm:validation:264` | positive | `afrisenti-orm:test:2059` | positive |
| `73a993ada318839a9e95ae81a34341d0ba4c623af2bb29a89e4829e5fb87675c` | `afrisenti-orm:validation:265` | negative | `afrisenti-orm:test:1576` | neutral |
| `08370328388045fc200bcff1ab52a8e8cb8913afae3e198c7f78ae0a235e2969` | `afrisenti-orm:validation:270` | neutral | `afrisenti-orm:test:1471` | negative |
| `d769e05bede222352a58b7e7dc11894b2ee0b43592c5ceed2be59dd84550648f` | `afrisenti-orm:validation:274` | negative | `afrisenti-orm:test:1661` | neutral |
| `d4a7a604ce0b094bb5477891cb411c0a6f34919da6206ed02c6949fdebed358a` | `afrisenti-orm:validation:276` | neutral | `afrisenti-orm:test:1502` | negative |
| `7f21e7792e433ab5f8487dbc414e0d2e7d00c7ded266c6b22a7355ce98874ef9` | `afrisenti-orm:validation:277` | positive | `afrisenti-orm:test:1972` | neutral |
| `b61643200cd97e513e2a91adecff9d3b8b3a34c3d404aca3c8bf010f5b10c3da` | `afrisenti-orm:validation:278` | negative | `afrisenti-orm:test:1550` | positive |
| `e3685425489455346aaffc65faf0c088ab98354ec276adc1f6646c7755e99a80` | `afrisenti-orm:validation:279` | negative | `afrisenti-orm:test:1518` | negative |
| `3967562e7e37b7705a18fcfbe9cccc25040c86e8fe0af295048d045537428b7f` | `afrisenti-orm:validation:282` | positive | `afrisenti-orm:test:1835` | neutral |
| `acfc790d0c83206ac44904e015b741eea0b86ab284a15511929ee8f64108da53` | `afrisenti-orm:validation:288` | positive | `afrisenti-orm:test:2028` | negative |
| `532d5b28e2f31bc651f856cfd28ef8147b3f213321135646de865f15fc7d7ba2` | `afrisenti-orm:validation:290` | positive | `afrisenti-orm:test:1956` | positive |
| `de22ad3753788332a7849f2f02d2fc71ecb132de81bfd3eb74ab0d5d127f7ceb` | `afrisenti-orm:validation:291` | neutral | `afrisenti-orm:test:1947` | neutral |
| `64a51971eb09953b59acc5f7678024a6690f508e462ff30e604c95f64b227122` | `afrisenti-orm:validation:294` | positive | `afrisenti-orm:test:2007` | negative |
| `cbf7f1f200566d23858a80cccd09da2429bdeda60d013a93ed63f517999afd88` | `afrisenti-orm:validation:295` | negative | `afrisenti-orm:test:1483` | neutral |
| `22ff857d73df93596a6428a699b4bf2532c4c671fd4ac891e35138ab266854d9` | `afrisenti-orm:validation:296` | positive | `afrisenti-orm:test:1680` | negative |
| `ff6a1f6f6ed69bd3aa7e661eefbf204e7af631b040fd4e93c1735a1840aa6132` | `afrisenti-orm:validation:299` | negative | `afrisenti-orm:test:1486` | neutral |
| `6c4d7d8ab8488846ad1a424601e1c1285971396cdd22739c8b74a234886f67ec` | `afrisenti-orm:validation:301` | negative | `afrisenti-orm:test:1719` | neutral |
| `cfbbe62bf0e7736391947067cc1e30a650bb7fac286e027cf0ee403b86a12484` | `afrisenti-orm:validation:303` | negative | `afrisenti-orm:test:2029` | negative |
| `422eca2c999f0171fa953b0a1303d5f1e63ad5b7a7cc167666a5813bdf253b6e` | `afrisenti-orm:validation:304` | positive | `afrisenti-orm:test:1939` | neutral |
| `35cdfa3f2ea885988e4f906c690c0049cd087be21448e74f4801112e49ef98ed` | `afrisenti-orm:validation:305` | positive | `afrisenti-orm:test:1556` | positive |
| `b9e531171bd028a8cb0a1ba5e326b760a8225af658851b953f34d5376751224b` | `afrisenti-orm:validation:307` | neutral | `afrisenti-orm:test:1643` | neutral |
| `c2ab9b981ebccfdd7877fff0bf158103b357d484a1aca2829025ad47133ab8f4` | `afrisenti-orm:validation:314` | negative | `afrisenti-orm:test:1975` | positive |
| `0618dcbdf078876ad4cec4ee56523324a00ae37eec2d177392766fdfe7b9ad34` | `afrisenti-orm:validation:315` | neutral | `afrisenti-orm:test:1589` | neutral |
| `b8eed0c7dab3b320557695969dce6d4a32a8a1c4b4378f88c6e97627ccdee2d7` | `afrisenti-orm:validation:318` | neutral | `afrisenti-orm:test:1831` | neutral |
| `c8c756f21668f0129d733d25fe2eec7312aa7567ee8b96c8be929a1a56b83631` | `afrisenti-orm:validation:321` | neutral | `afrisenti-orm:test:1688` | neutral |
| `f9b09da0bd6b12d3bb6f1788ca08849929f01705fc7f11825aa12039b791bd4c` | `afrisenti-orm:validation:323` | negative | `afrisenti-orm:test:1728` | negative |
| `c6a62e6f32b0a105e4baa95d9ab3af45c045d46b306a24d8b99f3ffae3475800` | `afrisenti-orm:validation:327` | positive | `afrisenti-orm:test:1706` | neutral |
| `36fab5853f1cb09bd55e90491f008863a05bd3f1807e0d9fbb9f037e59aa3068` | `afrisenti-orm:validation:329` | positive | `afrisenti-orm:test:1980` | negative |
| `8abef129ab9c3717a150cee8a02a65add0289f9f4e822d59ad2e78c7ae073f2a` | `afrisenti-orm:validation:331` | negative | `afrisenti-orm:test:2054` | positive |
| `e7da30e1a323028fd55648e11a7eb5ab221b7fcec36a1448319d06b01d693e56` | `afrisenti-orm:validation:332` | neutral | `afrisenti-orm:test:1666` | neutral |
| `34bc4df8ea643a37ab6d9c2a7634134bec28c4d787d2977e8550ce8703f74d56` | `afrisenti-orm:validation:334` | neutral | `afrisenti-orm:test:1905` | neutral |
| `0c465c4a5b0ce72d6d0eb262a2eddcc6e0affe3eb4f73c58d14af0f1885bda10` | `afrisenti-orm:validation:336` | neutral | `afrisenti-orm:test:1938` | neutral |
| `42f07f168d22253fc23c36cd0c823e519b6c75b554702a95176e52cd02eb1871` | `afrisenti-orm:validation:337` | negative | `afrisenti-orm:test:1656` | neutral |
| `6e2c63fed56d492e53b818f8aac54f9ffa838357a38834743037a314482313a7` | `afrisenti-orm:validation:338` | neutral | `afrisenti-orm:test:2086` | negative |
| `46432d17b56daa6ae81a86c5e9a71aeae67914623e3d466627dd9e762e52945a` | `afrisenti-orm:validation:339` | positive | `afrisenti-orm:test:2008` | positive |
| `3b32f496544623a024654f285cdb3879dc82e9e51be5634b31c3f3f8c790f4bf` | `afrisenti-orm:validation:343` | positive | `afrisenti-orm:test:1863` | neutral |
| `62307b006474fe5a178f0303f9b71db0e9d0f8cba320db49f542bf8ff2056cfb` | `afrisenti-orm:validation:346` | neutral | `afrisenti-orm:test:1538` | negative |
| `b7b1ede327c2aa33f1b692e674de4a3316fa0ed921c788ae0339fac47fd93e29` | `afrisenti-orm:validation:347` | positive | `afrisenti-orm:test:2050` | negative |
| `847c77eafd81718d22b3870dafbdf96d06820ea048afa88a87b9cffc2522fff1` | `afrisenti-orm:validation:349` | positive | `afrisenti-orm:test:1957` | negative |
| `46c389a983cde2c8c02544beb36b67968cc45ea5a0b157c3a8660cdaf0049c25` | `afrisenti-orm:validation:353` | neutral | `afrisenti-orm:test:2039` | negative |
| `1f8307e6dc980cf249230577461709178f377b6941e25e454340170f1a38a7cf` | `afrisenti-orm:validation:354` | negative | `afrisenti-orm:test:1605` | negative |
| `01b5b8456f2fa0cc7b05d85711730e56f7c870bc4586816dc493614a6501e06e` | `afrisenti-orm:validation:356` | neutral | `afrisenti-orm:test:1484` | neutral |
| `38474986000e22871883a4cfcd186d46d335f85fd02d2bf02890cfe79c73bb1b` | `afrisenti-orm:validation:357` | neutral | `afrisenti-orm:test:1884` | neutral |
| `addd9322e7a5e5b8c3c725e206883150216c21dba3b4fbb0f24c3fbfb2ccfa6a` | `afrisenti-orm:validation:358` | negative | `afrisenti-orm:test:1511` | neutral |
| `c7e60a9ecdf9b8707ec507530357945d6c317773a118f12cd567e95936c59bd4` | `afrisenti-orm:validation:360` | neutral | `afrisenti-orm:test:1942` | negative |
| `ed72e34e032baaaf361dd08196e9b547fbf4b4d92bb56252d23d1c4f1e924164` | `afrisenti-orm:validation:362` | neutral | `afrisenti-orm:test:2091` | neutral |
| `e12852352cef159661ceb8135074b66a0b1ced4fed2026dfaa32a5e4e708bbd2` | `afrisenti-orm:validation:365` | positive | `afrisenti-orm:test:1943` | neutral |
| `e3641667c6da1ae3bb936d1c506d9629144feb1a74712e23d0f05529a5688b1c` | `afrisenti-orm:validation:371` | neutral | `afrisenti-orm:test:1795` | positive |
| `8cdf04c8ff63caf42db5c66f23d4f19a872d4657c91d658a164f3d2e40715e9c` | `afrisenti-orm:validation:373` | neutral | `afrisenti-orm:test:1967` | positive |
| `4ebdeec6959dc685e33f8b43345e2777f51613e5724887d3fe0356616a712131` | `afrisenti-orm:validation:375` | neutral | `afrisenti-orm:test:1718` | neutral |
| `ff6d2323aa4b8ffdec71265099bcbc52547af75f02ce74b2a5174864e21791e6` | `afrisenti-orm:validation:376` | neutral | `afrisenti-orm:test:1624` | neutral |
| `824483ca29c611f05a06020fab195280b5bb76cae2165a0c6b28121756eab292` | `afrisenti-orm:validation:380` | neutral | `afrisenti-orm:test:2061` | neutral |
| `7950c4d14ec220f6922fa90c0699a8d3918b72a6f0252799a07c89d9618ff264` | `afrisenti-orm:validation:381` | negative | `afrisenti-orm:test:1824` | neutral |
| `c004a55cabb18b290f0ee909fdd819a20dda9c32f887a29a11dd8ad8f3fe25ac` | `afrisenti-orm:validation:383` | negative | `afrisenti-orm:test:1526` | neutral |
| `14fc674e663c1f4352e9a69a73f8e02fc0889e6517adf63d6994a5658aa27102` | `afrisenti-orm:validation:384` | negative | `afrisenti-orm:test:1804` | neutral |
| `9f6f051d7e106d9b852985d4d759b7d104fe129df067669f012ed899ed146408` | `afrisenti-orm:validation:391` | positive | `afrisenti-orm:test:1772` | neutral |
| `5b35fc1cd2bba3e6796143079277341e4cd45d74bf07af69e46f42c3ec492288` | `afrisenti-orm:validation:392` | neutral | `afrisenti-orm:test:2083` | neutral |
| `ff707bca7e7a20727f795ef2bcc885be27dc0d3c669fcb3e83e65bf21606b184` | `afrisenti-orm:validation:395` | negative | `afrisenti-orm:test:1823` | neutral |

## Test texts with more than one sentiment label

Fourteen distinct test texts have more than one label. They cover 63 test rows. None of the 14 also appear in the validation file. The labels below are in file order.

| Text SHA-256 | Rows | Labels in file order | Record ids |
| --- | ---: | --- | --- |
| `6ffb9161abd1bc2d1aaea1456e2490026d476a84fa5dd5777dab6a15d2b18d0a` | 25 | negative, negative, negative, negative, negative, negative, negative, negative, negative, neutral, negative, negative, negative, negative, negative, negative, negative, negative, negative, neutral, negative, negative, negative, negative, negative | `afrisenti-orm:test:11`, `afrisenti-orm:test:12`, `afrisenti-orm:test:73`, `afrisenti-orm:test:80`, `afrisenti-orm:test:82`, `afrisenti-orm:test:116`, `afrisenti-orm:test:177`, `afrisenti-orm:test:246`, `afrisenti-orm:test:261`, `afrisenti-orm:test:310`, `afrisenti-orm:test:314`, `afrisenti-orm:test:325`, `afrisenti-orm:test:330`, `afrisenti-orm:test:389`, `afrisenti-orm:test:390`, `afrisenti-orm:test:401`, `afrisenti-orm:test:414`, `afrisenti-orm:test:445`, `afrisenti-orm:test:475`, `afrisenti-orm:test:524`, `afrisenti-orm:test:539`, `afrisenti-orm:test:555`, `afrisenti-orm:test:588`, `afrisenti-orm:test:634`, `afrisenti-orm:test:654` |
| `f2d398477629641f30bdaf4e88f2bdd51f316bc8fcb3744869f821127ed5cdea` | 2 | negative, neutral | `afrisenti-orm:test:109`, `afrisenti-orm:test:351` |
| `b49f94092201c02a782729979bdc3af47b7168353f152906f45706ac12f3527f` | 9 | neutral, neutral, positive, positive, positive, positive, positive, neutral, negative | `afrisenti-orm:test:260`, `afrisenti-orm:test:280`, `afrisenti-orm:test:376`, `afrisenti-orm:test:416`, `afrisenti-orm:test:471`, `afrisenti-orm:test:556`, `afrisenti-orm:test:614`, `afrisenti-orm:test:617`, `afrisenti-orm:test:624` |
| `1419b00b08d275c7df59d11291beeb2a2c98b5ccf9ce8e30b0c54accdc2e6358` | 2 | neutral, positive | `afrisenti-orm:test:998`, `afrisenti-orm:test:1019` |
| `29dcd812630df502001b7760408541988e017ea2345dafc529e1bf952b1aeeae` | 2 | negative, neutral | `afrisenti-orm:test:1048`, `afrisenti-orm:test:1097` |
| `f866b7588a3c44d667d5a7a2e0ed54eaa0cc4693bba138a85d1433538c84b103` | 2 | neutral, negative | `afrisenti-orm:test:1081`, `afrisenti-orm:test:1083` |
| `cc3a1779c879fe9097b34d41b92cab10a34dbf619c4ff8c9708044326fe6abe8` | 3 | neutral, negative, negative | `afrisenti-orm:test:1171`, `afrisenti-orm:test:1180`, `afrisenti-orm:test:1258` |
| `f692fc0e454b2e0effc092aa9287fb1869eef3d6f61b008d228cc5251b5df115` | 2 | negative, positive | `afrisenti-orm:test:1264`, `afrisenti-orm:test:1272` |
| `16c5466f5798a9bed75d0bd9360706bcba1214b645e9f55639fa364c1ed9b9cc` | 2 | neutral, negative | `afrisenti-orm:test:1269`, `afrisenti-orm:test:1298` |
| `9bb32ee88d649af301b8831819236bab92985b9025f8f5ac7329bddff9b6a60f` | 2 | negative, positive | `afrisenti-orm:test:1287`, `afrisenti-orm:test:1288` |
| `2bc1334abdfcd9026a60cfb88b0db3783492628bc0adbc48b434f82167572ec3` | 3 | positive, negative, positive | `afrisenti-orm:test:1350`, `afrisenti-orm:test:1355`, `afrisenti-orm:test:1360` |
| `cdb8da81b344fa02c5feebea0e90abc61395c8c08b2a9a8656ada34b30720531` | 2 | positive, neutral | `afrisenti-orm:test:1358`, `afrisenti-orm:test:1359` |
| `5bdfe3dc2ef4f69017378ebf47801165dbfdfe224cc9abadab06c634b629eeac` | 2 | neutral, negative | `afrisenti-orm:test:1432`, `afrisenti-orm:test:1444` |
| `15bc415d8d48860f264b64a6c1f2e1911351f8a20fbbaaf77e46617b51bfc9f4` | 5 | negative, negative, neutral, neutral, positive | `afrisenti-orm:test:1453`, `afrisenti-orm:test:1454`, `afrisenti-orm:test:1455`, `afrisenti-orm:test:1460`, `afrisenti-orm:test:1463` |

One text accounts for 25 of the 63 rows: SHA-256 `6ffb9161abd1bc2d1aaea1456e2490026d476a84fa5dd5777dab6a15d2b18d0a`, with 23 `negative` rows and 2 `neutral` rows. The other 13 texts have 2 to 9 rows.

## Recommended policy

This policy is a recommendation. It has not been applied.

1. Keep every original row in both files.
2. Do not choose a replacement label for a conflict, and do not copy a validation label onto a test row.
3. A later derived manifest may mark a row as `overlap` or `label_conflict`. The mark is an extra field. It is not a deletion.
4. Until a person adjudicates the 14 conflicts, hold those 63 test rows out of the headline test score and report the number held out. Also report the score on the full published test file.
5. For the 186 overlapping test rows, report a second score that holds them out. Keep them in the published split.
6. Adjudication, if the group wants one gold label, follows `docs/annotation_governance.md` and writes a new label beside the originals.
