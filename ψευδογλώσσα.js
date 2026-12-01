/*
Language: Ψευδογλώσσα (αλγόριθμος) του σχολικού βιβλίου
*/
var algorithmos = function(hljs) {
	var IDENT_RE_EL = '[a-zA-Zα-ωΑ-Ωά-ώΆ-Ώϊϋΐΰ][a-zA-Zα-ωΑ-Ωά-ώΆ-Ώϊϋΐΰ0-9_]*';
	var KEYWORDS = {
		keyword:
			'Αλγόριθμος Τέλος Δεδομένα Αποτελέσματα Διαδικασία Συνάρτηση Τέλος_διαδικασίας Τέλος_συνάρτησης Κάλεσε ' +
			'Διάβασε Εκτύπωσε Εμφάνισε ' +
			'Αν αν τότε αλλιώς_αν αλλιώς Αλλιώς Τέλος_αν ' +
			'Επίλεξε Περίπτωση Τέλος_επιλογών ' +
			'Όσο επανάλαβε Τέλος_επανάληψης Αρχή_επανάληψης Μέχρις_ότου Για από μέχρι με_βήμα ' +
			'div mod και ή όχι',
		literal:
			'Αληθής Ψευδής',
		built_in:
			'Τ_Ρ Α_Μ Α_Τ ΗΜ ΣΥΝ ΕΦ ΛΟΓ Ε'
	};
	return {
		aliases: ['algo', 'ψευδογλώσσα'],
		case_insensitive: false,
		lexemes: IDENT_RE_EL,
		keywords: KEYWORDS,
		contains: [
			{ className: 'string', begin: /["“]/, end: /["”]/ },
			{ className: 'string', begin: /'/, end: /'/ },
			{ className: 'comment', begin: /\/\//, end: /\/\// },
			{ className: 'symbol', begin: /←|\+|\-|\*|\/|\^|<|>|=|\[|\]|\(|\)/ },
			hljs.NUMBER_MODE,
			hljs.COMMENT('!', '$')
		]
	};
};
