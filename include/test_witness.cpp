#include "dgzone_set.hpp"

#include <iostream>

#include "zone_set.hpp"
#include "utils.hpp"
#include "indexed_zone.hpp"

#include <gmp.h>
#include <gmpxx.h>

using namespace std;
using namespace timedrel;

#include <iostream>

void print_witnesses(zone<mpq_class> &zres, zone<mpq_class> &z1, 
	zone<mpq_class> z2, zone<mpq_class> target){

	auto zw_pair = zone_witnesses_sequential_composition(zres, z1, z2, target);

	auto z1_witness = zw_pair.first;
	auto z2_witness = zw_pair.second;

	cout<<z1<<endl;
	cout<<"-------------------"<<endl;
	cout<<z2<<endl;
	cout<<"-------------------"<<endl;
	cout<<zres<<endl;
	cout<<"-------------------"<<endl;
	cout<<target<<endl;
	cout<<"-------------------"<<endl;
	cout<<"-------------------"<<endl;
	cout<<z1_witness<<endl;
	cout<<"-------------------"<<endl;
	cout<<z2_witness<<endl;

}

int main(){
	zone<mpq_class> z1 = zone<mpq_class>::make({0,100,200,500,150,180});
	zone<mpq_class> z2 = zone<mpq_class>::make({210,350,300,500,10,100});

	auto zres = zone<mpq_class>::concatenation(z1, z2);

	auto target_whole_zone = zres;

	auto target_corner_period = zone<mpq_class>::make_from_period_both_anchor(40, 320);

	auto target_interior_period = zone<mpq_class>::make_from_period_both_anchor(80, 350);

	auto target_corner_zone = 
		zone<mpq_class>::make({40,50,320,330,200,280}, {1,1,1,1,0,1});

	print_witnesses(zres, z1, z2, target_whole_zone);
	cout<<"=============================="<<endl;
	print_witnesses(zres, z1, z2, target_corner_period);
	cout<<"=============================="<<endl;
	print_witnesses(zres, z1, z2, target_interior_period);
	cout<<"=============================="<<endl;
	print_witnesses(zres, z1, z2, target_corner_zone);
	cout<<"=============================="<<endl;

}

