$fn = 50;

difference() {
	union() {
		translate(v = [0, 0, -1]) {
			hull() {
				translate(v = [-47.0, 47.0, 0]) {
					cylinder(h = 14.0, r = 5);
				}
				translate(v = [47.0, 47.0, 0]) {
					cylinder(h = 14.0, r = 5);
				}
				translate(v = [-47.0, -47.0, 0]) {
					cylinder(h = 14.0, r = 5);
				}
				translate(v = [47.0, -47.0, 0]) {
					cylinder(h = 14.0, r = 5);
				}
			}
		}
	}
	union() {
		translate(v = [-45.0, -45.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [-45.0, -30.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [-45.0, -15.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [-45.0, 0.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [-45.0, 15.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [-45.0, 30.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [-45.0, 45.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [-30.0, -45.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [-15.0, -45.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [0.0, -45.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [15.0, -45.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [30.0, -45.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [45.0, -45.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [45.0, -30.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [45.0, -15.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [45.0, 0.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [45.0, 15.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [45.0, 30.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [45.0, 45.0, -2]) {
			cylinder(h = 16.0, r = 3.25);
		}
		translate(v = [-45.0, -37.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [-45.0, -22.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [-45.0, -7.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [-45.0, 7.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [-45.0, 22.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [-45.0, 37.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [-37.5, -45.0, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [-22.5, -45.0, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [-7.5, -45.0, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [7.5, -45.0, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [22.5, -45.0, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [37.5, -45.0, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [45.0, -37.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [45.0, -22.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [45.0, -7.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [45.0, 7.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [45.0, 22.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [45.0, 37.5, -2]) {
			cylinder(h = 16.0, r = 1.8);
		}
		translate(v = [0.0, -40.25, 1]) {
			linear_extrude(height = 24) {
				polygon(points = [[-38.5, 0], [-38.5, 96], [38.5, 96], [38.5, 0]]);
			}
		}
	}
}
