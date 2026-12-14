$fn = 50;

difference() {
	union() {
		translate(v = [0, 0, -1]) {
			hull() {
				translate(v = [-62.0, 39.5, 0]) {
					cylinder(h = 15.0, r = 5);
				}
				translate(v = [62.0, 39.5, 0]) {
					cylinder(h = 15.0, r = 5);
				}
				translate(v = [-62.0, -39.5, 0]) {
					cylinder(h = 15.0, r = 5);
				}
				translate(v = [62.0, -39.5, 0]) {
					cylinder(h = 15.0, r = 5);
				}
			}
		}
	}
	union() {
		translate(v = [-60.0, -37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [-60.0, -22.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [-60.0, -7.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [-60.0, 7.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [-60.0, 22.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [-60.0, 37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [-45.0, -37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [-30.0, -37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [-15.0, -37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [0.0, -37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [15.0, -37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [30.0, -37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [45.0, -37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [60.0, -37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [60.0, -22.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [60.0, -7.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [60.0, 7.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [60.0, 22.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [60.0, 37.5, -2]) {
			cylinder(h = 17.0, r = 3.25);
		}
		translate(v = [-60.0, -30.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [-60.0, -15.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [-60.0, 0.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [-60.0, 15.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [-60.0, 30.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [-52.5, -37.5, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [-37.5, -37.5, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [-22.5, -37.5, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [-7.5, -37.5, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [7.5, -37.5, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [22.5, -37.5, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [37.5, -37.5, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [52.5, -37.5, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [60.0, -30.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [60.0, -15.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [60.0, 0.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [60.0, 15.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [60.0, 30.0, -2]) {
			cylinder(h = 17.0, r = 1.8);
		}
		translate(v = [0.0, -32.75, 1]) {
			linear_extrude(height = 26) {
				polygon(points = [[-51, 0], [-51, 80], [51, 80], [51, 0]]);
			}
		}
	}
}
