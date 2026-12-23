#ifndef TIMEDREL_indexed_zone_HPP
#define TIMEDREL_indexed_zone_HPP 1

#define NUM_TRIES (1000000)

#include <cassert>
#include <bits/stdc++.h>
#include <utility>
#include <cmath>
#include <random>

#include "gen_zone.hpp"
#include "utils.hpp"
#include "zone.hpp"



// Use (void) to silence unused warnings.
#define assertm(exp, msg) assert(((void)msg, exp))

namespace timedrel {

/*
The indexed_zone contains indices to track itself and the zones that were operated on to create it.
*/
template <class T>
class indexed_zone: public gen_zone{
    int myid;
    std::vector<int> chids;
    timedrel::zone<T> myzone = timedrel::zone<T>::make({0,0,0,0,0,0});
  public:
  	indexed_zone(timedrel::zone<T> &mz, int inmyid, int inchid1, int inchid2){
  	    this->myzone = mz;
  		this->myid   = inmyid;
        (this->chids).push_back(inchid1);
        (this->chids).push_back(inchid2);
  	}
    indexed_zone(const timedrel::zone<T> &mz, int inmyid, std::vector<int> chids){
        this->myzone = mz;
        this->myid = inmyid;
        this->set_chids(chids);
    }
    const std::vector<int> get_chids() const{
        return this->chids;
    }
    void set_chids(std::vector<int> inchids){
        this->chids = inchids;
    }
  	void set_myid(int inid){
  		myid = inid;
  	}
  	timedrel::zone<T> get_myzone() const {
  	    return myzone;
  	}
  	int get_myid() const {
  		return myid;
  	}
  	virtual bool compare_less_bmin(const std::shared_ptr<gen_zone> &c){
  	    std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(c);
        return myzone.get_bmin() < (iz->get_myzone()).get_bmin();
    }
    virtual bool compare_less_emin(const std::shared_ptr<gen_zone> &c){
    	std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(c);
        return myzone.get_emin() < (iz->get_myzone()).get_emin();
    }
    virtual bool compare_less_bmax_bmin(const std::shared_ptr<gen_zone> &c){
    	std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(c);
        return myzone.get_bmax() < (iz->get_myzone()).get_bmin();
    }
    virtual bool compare_less_emin_bmin(const std::shared_ptr<gen_zone> &c){
    	std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(c);
        return myzone.get_emin() < (iz->get_myzone()).get_bmin();
    }
    virtual bool compare_less_bmax_emin(const std::shared_ptr<gen_zone> &c){
        std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(c);
        return myzone.get_bmax() < (iz->get_myzone()).get_emin();   
    }
    virtual bool compare_less_emax_bmin(const std::shared_ptr<gen_zone> &c){
        std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(c);
        return myzone.get_emax() < (iz->get_myzone()).get_bmin();
    }
    virtual bool compare_less_bmin_bmax(const std::shared_ptr<gen_zone> &c){
        std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(c);
        return myzone.get_bmin() < (iz->get_myzone()).get_bmax();   
    }
    virtual bool includes(const std::shared_ptr<gen_zone> &c){
    	std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(c);
        return timedrel::zone<T>::includes(myzone, iz->get_myzone());
    }
    virtual std::shared_ptr<gen_zone> clone(){
        return std::make_shared<indexed_zone<T>>(myzone, myid, chids);
    }
    virtual std::shared_ptr<gen_zone> intersection(const std::shared_ptr<gen_zone> &gz){
    	std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(gz);
    	timedrel::zone<T> izres = timedrel::zone<T>::intersection(this->get_myzone(), iz->get_myzone());
    	// Put the invalid -1 for myid
    	return std::make_shared<indexed_zone<T>>(izres, -1, this->get_myid(), iz->get_myid());
    }
    virtual std::shared_ptr<gen_zone> concatenation(const std::shared_ptr<gen_zone> &gz){
        // When concatenation we also concatenate the list of child ids
        std::shared_ptr<indexed_zone<T>> iz = std::dynamic_pointer_cast<indexed_zone<T>>(gz);
        timedrel::zone<T> izres = timedrel::zone<T>::concatenation(this->get_myzone(), iz->get_myzone());
        // Put the invalid -1 for myid
        std::vector<int> reschids1 = this->get_chids();
        std::vector<int> reschids2 = iz->get_chids();
        reschids1.insert(reschids1.end(), reschids2.begin(), reschids2.end() );
        return std::make_shared<indexed_zone<T>>(izres, -1, reschids1);
    }
    virtual bool is_nonempty(){
    	return (this->get_myzone()).is_nonempty();
    }
};

template <class T>
inline std::ostream& operator<<(
    std::ostream &os, const indexed_zone<T> &z){
	os<<"("<<z.get_myzone()<<")-->";
	os<<"("<<z.get_myid()<<")-->(";
    std::vector<int> chvec = z.get_chids();
    for(int i=0; i < chvec.size(); i++){
        if(not (i == (chvec.size()-1) ) ){
            os<<chvec[i]<<",";    
        }else{
            os<<chvec[i];
        }
        
    }
    os<<")";
    return os;
}

// Check if interval is in zone.
template <class T>
bool zone_contains_interval(const timedrel::zone<T> &z, T t1, T t2){
    auto t1_t2 = timedrel::zone<T>::make({t1,t1,t2,t2,t2-t1,t2-t1},{1,1,1,1,1,1});
    return timedrel::zone<T>::includes(z, t1_t2);
}

// Intended to work for only float, double and mpq_class (rationals).
// Get interior point of zone.
template <class T>
std::pair<T,T> zone_interior_point(timedrel::zone<T> &z){
    assertm((std::is_same<float, T>::value or
            std::is_same<double, T>::value or 
            std::is_same<mpq_class, T>::value)
            , "Type not supported (only float, double and rationals supported).");
    srand(time(0));
    for(int i=0;i < NUM_TRIES; i++){
        // Code repetition avoidable?
        if(std::is_same<mpq_class,T>::value){
            double dr1 = (double)(rand()) / (double)(RAND_MAX);
            double dr2 = (double)(rand()) / (double)(RAND_MAX);
            auto r1 = mpq_class(dr1);
            auto r2 = mpq_class(dr2);
            auto lb = z.get_bmin().value + r1 * (z.get_bmax().value-z.get_bmin().value);
            auto ub = z.get_emin().value + r2 * (z.get_emax().value-z.get_emin().value);
            if(zone_contains_interval(z, lb, ub)){
                return std::pair<T,T>(lb, ub);
            }
        }else if(std::is_same<float,T>::value or std::is_same<double,T>::value){
            auto r1 = (T)(rand()) / (T)(RAND_MAX);
            auto r2 = (T)(rand()) / (T)(RAND_MAX);
            auto lb = z.get_bmin().value + r1 * (z.get_bmax().value-z.get_bmin().value);
            auto ub = z.get_emin().value + r2 * (z.get_emax().value-z.get_emin().value);
            if(zone_contains_interval(z, lb, ub)){
                return std::pair<T,T>(lb, ub);
            }
        }
    }
    // If we can't find an interior point return an invalid point.
    return std::pair<T,T>(-1,-1);
}

/**
 * TODO: Rewrite this as division set and witness in zone class
 **/

// Intended to work for only float, double and mpq_class (rationals).
// Find t2 such that (t1,t2) in z1 and (t2,t3) in z2 and (t1, t3) in zres.
template <class T>
T infer_seq_comp(const timedrel::zone<T> &zres, const timedrel::zone<T> &z1, const timedrel::zone<T> &z2, 
    const std::pair<T,T> &inival, bool random=false){
    assertm((std::is_same<float, T>::value or
            std::is_same<double, T>::value or 
            std::is_same<mpq_class, T>::value)
            , "Type not supported (only float, double and rationals supported).");
    T t1 = inival.first;
    T t3 = inival.second;
    // TODO: Check if (t1,t3) in zres
    auto t1_t3 = timedrel::zone<T>::make({t1,t1,t3,t3,t3-t1,t3-t1},{1,1,1,1,1,1});
    assertm(timedrel::zone<T>::includes(zres, t1_t3), "Point not in the zone!");

    // TODO: This might be violated due to floating point imprecision
    if(std::is_same<mpq_class, T>::value){
        assertm(zres==timedrel::zone<T>::concatenation(z1, z2), "Inconsistency infer seq comp!");    
    }

    // Find upper bound on t2
    auto c2 =    z1.get_emax();
    auto cp1 =   z2.get_bmax();

    auto ubc3 =  z1.get_dmax();
    auto ubt1 =  timedrel::upper_bound<T>(t1, 1);
    auto ubr3 =  timedrel::upper_bound<T>::add(ubc3, ubt1);

    auto ubcp4 = timedrel::upper_bound<T>(-z2.get_dmin().value, 
                 z2.get_dmin().sign);
    auto ubt3 =  timedrel::upper_bound<T>(t3, 1);
    auto ubr4 =  timedrel::upper_bound<T>::add(ubcp4, ubt3);
    
    auto uba =   timedrel::upper_bound<T>::intersection(c2, cp1);
    auto ubb =   timedrel::upper_bound<T>::intersection(ubr3, ubr4);

    auto ubt2 =  timedrel::upper_bound<T>::intersection(uba, ubb);

    // Find lower bound on t2
    auto c5 =    z1.get_emin();
    auto cp6 =   z2.get_bmin();

    auto lbc4 =  z1.get_dmin();
    auto lbt1 =  timedrel::lower_bound<T>(t1, 1);
    auto lbr3 =  timedrel::lower_bound<T>::add(lbc4, lbt1);

    auto lbcp3 = timedrel::lower_bound<T>(-z2.get_dmax().value, 
                 z2.get_dmax().sign);
    auto lbt3 =  timedrel::lower_bound<T>(t3, 1);
    auto lbr4 =  timedrel::lower_bound<T>::add(lbcp3, lbt3);
    
    auto lba =   timedrel::lower_bound<T>::intersection(c5, cp6);
    auto lbb =   timedrel::lower_bound<T>::intersection(lbr3, lbr4);

    auto lbt2  = timedrel::lower_bound<T>::intersection(lba, lbb);

    if(random == false){
        // Return the mean of lower and upper bounds
        return (lbt2.value+ubt2.value)/2;    
    }

        /**
     * TODO: Support also int?
     * Does there always exist an int cut point?
     **/
    std::random_device rd;  // Will be used to obtain a seed for the random number engine
    std::mt19937 gen(rd()); // Standard mersenne_twister_engine seeded with rd()
    double rand_cut_point = -1;

    if(lbt2.value == ubt2.value){
        return lbt2.value;
    }else if(lbt2.sign == false and ubt2.sign == true){
        // Get (] sampling from [) sampling
        std::uniform_real_distribution<double> dis(-lbt2.value.get_d(), -ubt2.value.get_d());
        rand_cut_point = dis(gen);
        rand_cut_point = -rand_cut_point;
    }else if(lbt2.sign == false and ubt2.sign == false){
        // Sample from ()
        double lower = std::nextafter(lbt2.value.get_d(), ubt2.value.get_d());
        std::uniform_real_distribution<double> dis(lbt2.value.get_d(), ubt2.value.get_d());
        rand_cut_point = dis(gen);
    }else{
        // Sample from [) for both [] and [)
        std::uniform_real_distribution<double> dis(lbt2.value.get_d(), ubt2.value.get_d());
        rand_cut_point = dis(gen);
    }

    if(std::is_same<mpq_class, T>::value){
        return mpq_class(rand_cut_point);
    }else if(std::is_same<double, T>::value){
        return rand_cut_point;
    }else{
        return int(rand_cut_point);
    }
}


// Intended to work for only float, double and mpq_class (rationals).
// Find t2 such that (t1,t2) in z1 and (t2,t3) in z2 and (t1, t3) in zres.
template <class T>
T infer_seq_comp_debug(const timedrel::zone<T> &zres, const timedrel::zone<T> &z1, const timedrel::zone<T> &z2, 
    std::pair<T,T> &inival){
    assertm((std::is_same<float, T>::value or
            std::is_same<double, T>::value or 
            std::is_same<mpq_class, T>::value)
            , "Type not supported (only float, double and rationals supported).");
    std::cout<<">>>>>>"<<std::endl;
    T t1 = inival.first;
    std::cout<<t1<<std::endl;
    T t3 = inival.second;
    std::cout<<t3<<std::endl;
    // TODO: Check if (t1,t3) in zres
    auto t1_t3 = timedrel::zone<T>::make({t1,t1,t3,t3,t3-t1,t3-t1},{1,1,1,1,1,1});
    assertm(timedrel::zone<T>::includes(zres, t1_t3), "Point not in the zone!");

    // TODO: This might be violated due to floating point imprecision
    if(std::is_same<mpq_class, T>::value){
        assertm(zres==timedrel::zone<T>::concatenation(z1, z2), "Inconsistency infer seq comp!");    
    }

    // Find upper bound on t2
    auto c2 =    z1.get_emax();
    std::cout<<c2<<std::endl;
    auto cp1 =   z2.get_bmax();
    std::cout<<cp1<<std::endl;

    auto ubc3 =  z1.get_dmax();
    std::cout<<ubc3<<std::endl;
    auto ubt1 =  timedrel::upper_bound<T>(t1, 1);
    std::cout<<ubt1<<std::endl;
    auto ubr3 =  timedrel::upper_bound<T>::add(ubc3, ubt1);
    std::cout<<ubr3<<std::endl;

    auto ubcp4 = timedrel::upper_bound<T>(-z2.get_dmin().value, 
                 z2.get_dmin().sign);
    std::cout<<ubcp4<<std::endl;
    auto ubt3 =  timedrel::upper_bound<T>(t3, 1);
    std::cout<<ubt3<<std::endl;
    auto ubr4 =  timedrel::upper_bound<T>::add(ubcp4, ubt3);
    std::cout<<ubr4<<std::endl;

    auto uba =   timedrel::upper_bound<T>::intersection(c2, cp1);
    std::cout<<uba<<std::endl;
    auto ubb =   timedrel::upper_bound<T>::intersection(ubr3, ubr4);
    std::cout<<ubb<<std::endl;

    auto ubt2 =  timedrel::upper_bound<T>::intersection(uba, ubb);
    std::cout<<ubt2<<std::endl;

    // Find lower bound on t2
    auto c5 =    z1.get_emin();
    std::cout<<c5<<std::endl;
    auto cp6 =   z2.get_bmin();
    std::cout<<cp6<<std::endl;

    auto lbc4 =  z1.get_dmin();
    std::cout<<lbc4<<std::endl;
    auto lbt1 =  timedrel::lower_bound<T>(t1, 1);
    std::cout<<lbt1<<std::endl;
    auto lbr3 =  timedrel::lower_bound<T>::add(lbc4, lbt1);
    std::cout<<lbr3<<std::endl;

    auto lbcp3 = timedrel::lower_bound<T>(-z2.get_dmax().value, 
                 z2.get_dmax().sign);
    std::cout<<lbcp3<<std::endl;
    auto lbt3 =  timedrel::lower_bound<T>(t3, 1);
    std::cout<<lbt3<<std::endl;
    auto lbr4 =  timedrel::lower_bound<T>::add(lbcp3, lbt3);
    std::cout<<lbr4<<std::endl;
    
    auto lba =   timedrel::lower_bound<T>::intersection(c5, cp6);
    std::cout<<lba<<std::endl;
    auto lbb =   timedrel::lower_bound<T>::intersection(lbr3, lbr4);
    std::cout<<lbb<<std::endl;
    auto lbt2  = timedrel::lower_bound<T>::intersection(lba, lbb);
    std::cout<<lbt2<<std::endl;

    // Return the mean of lower and upper bounds
    std::cout<<"========================="<<std::endl;
    std::cout<<"{"<<inival.first<<","<<inival.second<<"}"<<std::endl;
    std::cout<<"zres:"<<zres<<std::endl;
    std::cout<<"z1:"<<z1<<std::endl;
    std::cout<<"z2:"<<z2<<std::endl;
    std::cout<<"["<<lbt2.value<<","<<ubt2.value<<"]"<<std::endl;
    std::cout<<"t2:"<<(lbt2.value+ubt2.value)/2<<std::endl;
    std::cout<<"========================="<<std::endl;
    // exit(0);

    return (lbt2.value+ubt2.value)/2;
}

/**
 * TODO: Rewrite this as witness
 **/

template <class T>
std::vector<std::pair<std::string,std::string>> infer_mult_seq_comp(const timedrel::zone<T> &res, 
    std::vector<timedrel::zone<T>> &zlist, const std::pair<std::string,std::string> &inival_str,
    bool random=false){
    assertm((std::is_same<float, T>::value or
            std::is_same<double, T>::value or 
            std::is_same<mpq_class, T>::value)
            , "Type not supported (only float, double and rationals supported).");

    auto inival = std::make_pair(mpq_class(inival_str.first), mpq_class(inival_str.second));
    T lb = inival.first;
    T ub = inival.second;

    // Check inclusion of (lb,ub) in res
    auto lb_ub = timedrel::zone<T>::make({lb,lb,ub,ub,ub-lb,ub-lb},{1,1,1,1,1,1});
    assertm(timedrel::zone<T>::includes(res, lb_ub), "Point not in the zone!");

    std::vector<std::pair<std::string,std::string>> ival_res(zlist.size(),{"-1","-1"});

    // Initialize accumulation vector
    auto tz = timedrel::zone<T>::make({0,0,0,0,0});
    std::vector<timedrel::zone<T>> seq_comp_acc(zlist.size(),tz);

    if(zlist.size()==0){
        return ival_res;
    }

    // Populate accumulation vector
    auto temp_acc = zlist[0];
    for(int i = 0; i < zlist.size(); i++){
        if(i == 0){
            seq_comp_acc[i] = temp_acc;
        }else{
            temp_acc = timedrel::zone<T>::concatenation(temp_acc, zlist[i]);
            seq_comp_acc[i] = temp_acc;
        }
    }

    // Check if the zones indeed lead to the result.
    // TODO: This might be violated due to floating point imprecision.
    if(std::is_same<mpq_class, T>::value){
        assertm(res == seq_comp_acc.back(),
            "Sequential composition of zones doesn't produce the result!");    
    }
    

    int j = zlist.size()-1;
    std::pair<T,T> temp_ival = inival;
    while(j >= 1){
        timedrel::zone<T> tzres = seq_comp_acc[j]; 
        timedrel::zone<T> tz1 = seq_comp_acc[j-1];
        timedrel::zone<T> tz2  = zlist[j];
        T tmid = infer_seq_comp(tzres, tz1, tz2, temp_ival, random);
        ival_res[j] = std::make_pair(tmid.get_str(), temp_ival.second.get_str());
        temp_ival.second = tmid;

        j--;
    }
    ival_res[0] = std::make_pair(temp_ival.first.get_str(), temp_ival.second.get_str());
    return ival_res;
}

/**
 * TODO: Zone witness multiple sequential compositions
 **/

template <class T>
std::vector<timedrel::zone<T>> zone_witnesses_mult_sequential_composition(const timedrel::zone<T> &res, 
    std::vector<timedrel::zone<T>> &zlist, const timedrel::zone<T> &parent_witness){
    assertm((std::is_same<float, T>::value or
            std::is_same<double, T>::value or 
            std::is_same<mpq_class, T>::value)
            , "Type not supported (only float, double and rationals supported).");

    assertm(timedrel::zone<T>::includes(zres, parent_witness), "Witness should be included in the zone");

    std::vector<timedrel::zone<T>> zone_list_res(zlist.size(),
        timedrel::zone<T>::universal());

    // Initialize accumulation vector
    auto tz = timedrel::zone<T>::make({0,0,0,0,0});
    std::vector<timedrel::zone<T>> seq_comp_acc(zlist.size(),tz);

    if(zlist.size()==0){
        return zone_list_res;
    }

    // Populate accumulation vector
    auto temp_acc = zlist[0];
    for(int i = 0; i < zlist.size(); i++){
        if(i == 0){
            seq_comp_acc[i] = temp_acc;
        }else{
            temp_acc = timedrel::zone<T>::concatenation(temp_acc, zlist[i]);
            seq_comp_acc[i] = temp_acc;
        }
    }

    // Check if the zones indeed lead to the result.
    // TODO: This might be violated due to floating point imprecision.
    if(std::is_same<mpq_class, T>::value){
        assertm(res == seq_comp_acc.back(),
            "Sequential composition of zones doesn't produce the result!");    
    }
    

    int j = zlist.size()-1;
    auto temp_witness = parent_witness;
    while(j >= 1){
        auto tzres = seq_comp_acc[j]; 
        auto tz1 = seq_comp_acc[j-1];
        auto tz2  = zlist[j];
        auto witness_pair = zone_witnesses_sequential_composition(tzres, tz1, tz2, temp_witness);
        zone_list_res[j] = witness_pair.second;
        temp_witness = witness_pair.first;

        j--;
    }
    zone_list_res[0] = temp_witness;
    return zone_list_res;
}


/**
 * TODO: Zone witnesses sequential composition
 **/
template<class T>
std::pair<timedrel::zone<T>, timedrel::zone<T>> zone_witnesses_sequential_composition(
        const timedrel::zone<T> &zres, const timedrel::zone<T> &z1, 
        const timedrel::zone<T> &z2, const timedrel::zone<T> &parent_witness){
    
    assertm(timedrel::zone<T>::includes(zres, parent_witness), "Witness should be included in the zone");

    auto c1 = z1.get_bmax();
    auto c2 = z1.get_emax();
    auto c3 = z1.get_dmax();
    auto c4 = z1.get_dmin();
    auto c5 = z1.get_emin();
    auto c6 = z1.get_bmin();

    auto cp1 = z2.get_bmax();
    auto cp2 = z2.get_emax();
    auto cp3 = z2.get_dmax();
    auto cp4 = z2.get_dmin();
    auto cp5 = z2.get_emin();
    auto cp6 = z2.get_bmin();

    auto d1 = parent_witness.get_bmax();
    auto d2 = parent_witness.get_emax();
    auto d3 = parent_witness.get_dmax();
    auto d4 = parent_witness.get_dmin();
    auto d5 = parent_witness.get_emin();
    auto d6 = parent_witness.get_bmin();

    /**
     * z1 witness
     **/

    auto f1 = timedrel::upper_bound<T>::intersection(
        c1,
        d1,
        timedrel::upper_bound<T>::add(d2,d4),
        timedrel::upper_bound<T>::add(cp2,d4)
        );
    auto f2 = timedrel::upper_bound<T>::intersection(
        c2,
        cp1,
        timedrel::upper_bound<T>::add(cp2,cp4),
        timedrel::upper_bound<T>::add(d2,cp4)
        );
    auto f3 = timedrel::upper_bound<T>::intersection(
        c3,
        timedrel::upper_bound<T>::add(d3,cp4)
        );
    auto f4 = timedrel::lower_bound<T>::intersection(
        c4,
        timedrel::lower_bound<T>::add(d4,cp3)
        );
    auto f5 = timedrel::lower_bound<T>::intersection(
        c5,
        cp6,
        timedrel::lower_bound<T>::add(d5,cp3),
        timedrel::lower_bound<T>::add(cp5,cp3)
        );
    auto f6 = timedrel::lower_bound<T>::intersection(
        c6,
        d6,
        timedrel::lower_bound<T>::add(d5,d3),
        timedrel::lower_bound<T>::add(cp5,d3)
        );

    auto z1_witness = timedrel::zone<T>::make(f6,f1,f5,f2,f4,f3);

    /**
     * z2 witness
     **/

    auto g1 = timedrel::upper_bound<T>::intersection(
        c2,
        cp1,
        timedrel::upper_bound<T>::add(c3,d1),
        timedrel::upper_bound<T>::add(c1,c3)
        );
    auto g2 = timedrel::upper_bound<T>::intersection(
        d2,
        cp2,
        timedrel::upper_bound<T>::add(c1,d3),
        timedrel::upper_bound<T>::add(d1,d3)
        );
    auto g3 = timedrel::upper_bound<T>::intersection(
        cp3,
        timedrel::upper_bound<T>::add(d3,c4)
        );
    auto g4 = timedrel::lower_bound<T>::intersection(
        cp4,
        timedrel::lower_bound<T>::add(d4,c3)
        );
    auto g5 = timedrel::lower_bound<T>::intersection(
        cp5,
        d5,
        timedrel::lower_bound<T>::add(c6,d4),
        timedrel::lower_bound<T>::add(d4,d6)
        );
    auto g6 = timedrel::lower_bound<T>::intersection(
        c5,
        cp6,
        timedrel::lower_bound<T>::add(c4,c6),
        timedrel::lower_bound<T>::add(c4,d6)
        );

    auto z2_witness = timedrel::zone<T>::make(g6,g1,g5,g2,g4,g3);

    return {z1_witness, z2_witness};

}



} // namespace timedrel

#endif // TIMEDREL_indexed_zone_HPP
